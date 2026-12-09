"""Search an OKF bundle.

Implements the retrieval side of ``superops-team/okf`` in Python:

* BM25 lexical search with identifier sub-word and CJK-bigram tokenization,
* heading-aware chunking for long bodies,
* optional semantic search when ``sentence-transformers``/``numpy`` are
  installed, and
* weighted Reciprocal Rank Fusion (RRF) of the two channels.

The lexical channel is always available; the semantic channel degrades to a
warning when its optional dependencies are missing.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import PurePosixPath
from typing import Literal

from beartype import beartype

from okfoo.importer import chunk_markdown
from okfoo.spec import Concept

Channel = Literal["lexical", "semantic", "both"]

_CAMEL_RE = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")
_SPLIT_RE = re.compile(r"[^0-9A-Za-z\u4e00-\u9fff]+")
_CJK_RE = re.compile(r"[\u4e00-\u9fff]")

RRF_K = 60
DEFAULT_LEXICAL_WEIGHT = 0.5
DEFAULT_SEMANTIC_WEIGHT = 0.5


@beartype
def tokenize(text: str) -> list[str]:
    """Tokenize text for BM25.

    Splits identifiers into sub-words (``okf_semantic_search`` →
    ``okf``/``semantic``/``search``) and CJK runs into overlapping bigrams,
    with no dictionary dependency.

    Args:
        text: Raw text.

    Returns:
        Lower-cased tokens.
    """
    tokens: list[str] = []
    for raw in _SPLIT_RE.split(text):
        if not raw:
            continue
        if _CJK_RE.search(raw):
            tokens.extend(_cjk_bigrams(raw))
            continue
        parts = _CAMEL_RE.sub(" ", raw).replace("_", " ").split()
        tokens.extend(part.lower() for part in parts if part)
    return tokens


@beartype
def _cjk_bigrams(text: str) -> list[str]:
    chars = [c for c in text if _CJK_RE.match(c)]
    if len(chars) == 1:
        return chars
    return ["".join(chars[i : i + 2]) for i in range(len(chars) - 1)]


@dataclass(frozen=True)
class SearchHit:
    """One search result."""

    concept: Concept
    score: float
    channel: Channel = "lexical"
    title: str = ""
    snippet: str = ""
    source: str = ""

    @property
    def path(self) -> str:
        """Bundle-relative concept path."""
        return self.concept.concept_id or (
            str(self.concept.path) if self.concept.path else ""
        )


@dataclass
class _Chunk:
    concept: Concept
    text: str
    title: str


@dataclass
class BM25Index:
    """In-memory BM25 index over concept chunks."""

    k1: float = 1.5
    b: float = 0.75
    _chunks: list[_Chunk] = field(default_factory=list)
    _tf: list[Counter[str]] = field(default_factory=list)
    _lengths: list[int] = field(default_factory=list)
    _df: Counter[str] = field(default_factory=Counter)
    _avg_length: float = 0.0

    @beartype
    def add(self, concept: Concept, *, max_chars: int = 1024) -> None:
        """Index one concept, splitting long bodies on headings."""
        title = concept.title or _stem(concept)
        chunks = chunk_markdown(concept.body, max_chars=max_chars) or [concept.body]
        for chunk in chunks:
            text = f"{title}\n{concept.description or ''}\n{chunk}"
            tokens = tokenize(text)
            if not tokens:
                continue
            counts = Counter(tokens)
            self._chunks.append(_Chunk(concept=concept, text=chunk, title=title))
            self._tf.append(counts)
            self._lengths.append(len(tokens))
            self._df.update(counts.keys())
            self._avg_length = (
                sum(self._lengths) / len(self._lengths) if self._lengths else 0.0
            )

    @classmethod
    @beartype
    def build(cls, concepts: Iterable[Concept], *, max_chars: int = 1024) -> BM25Index:
        """Build an index from concepts."""
        index = cls()
        for concept in concepts:
            index.add(concept, max_chars=max_chars)
        return index

    @property
    def size(self) -> int:
        """Number of indexed chunks."""
        return len(self._chunks)

    @beartype
    def search(self, query: str, *, top_k: int = 10) -> list[SearchHit]:
        """Rank chunks against a query.

        Args:
            query: Free-text query.
            top_k: Maximum number of hits.

        Returns:
            Hits sorted by descending BM25 score.
        """
        query_tokens = tokenize(query)
        if not query_tokens or not self._chunks:
            return []
        n = len(self._chunks)
        scores: list[float] = []
        for tf, length in zip(self._tf, self._lengths, strict=True):
            score = 0.0
            norm = self.k1 * (1 - self.b + self.b * (length / self._avg_length))
            for token in set(query_tokens):
                freq = tf.get(token, 0)
                if not freq:
                    continue
                df = self._df.get(token, 0)
                idf = math.log(1 + (n - df + 0.5) / (df + 0.5))
                score += idf * (freq * (self.k1 + 1)) / (freq + norm)
            scores.append(score)
        order = sorted(range(n), key=lambda i: (-scores[i], i))
        hits: list[SearchHit] = []
        for i in order[:top_k]:
            if scores[i] <= 0.0:
                break
            chunk = self._chunks[i]
            hits.append(
                SearchHit(
                    concept=chunk.concept,
                    score=scores[i],
                    channel="lexical",
                    title=chunk.title,
                    snippet=_snippet(chunk.text, query_tokens),
                    source=_source_of(chunk.concept),
                )
            )
        return hits


@beartype
def _stem(concept: Concept) -> str:
    if concept.path is not None:
        return concept.path.stem
    return concept.type


@beartype
def _source_of(concept: Concept) -> str:
    if concept.sources:
        return concept.sources[0].resource
    return concept.concept_id or ""


@beartype
def _snippet(text: str, tokens: Iterable[str], *, width: int = 160) -> str:
    lowered = text.lower()
    position = -1
    for token in tokens:
        position = lowered.find(token.lower())
        if position >= 0:
            break
    if position < 0:
        return text[:width].strip()
    start = max(0, position - width // 3)
    return text[start : start + width].strip()


# ---------------------------------------------------------------------------
# Optional semantic channel
# ---------------------------------------------------------------------------


class SemanticUnavailable(RuntimeError):
    """Raised when semantic search dependencies or a model are unavailable."""


@dataclass
class SemanticIndex:
    """Optional embedding index backed by ``sentence-transformers``."""

    model_name: str = "sentence-transformers/all-MiniLM-L6-v2"
    _embedder: object | None = None
    _chunks: list[_Chunk] = field(default_factory=list)
    _vectors: list[list[float]] = field(default_factory=list)

    @beartype
    def _load(self) -> object:
        if self._embedder is not None:
            return self._embedder
        try:
            from okfoo.embeddings import SentenceTransformerEmbedder

            self._embedder = SentenceTransformerEmbedder(self.model_name)
        except ImportError as exc:
            raise SemanticUnavailable(
                "semantic search needs the 'semantic' extra: "
                "pip install 'okfoo[semantic]'"
            ) from exc
        return self._embedder

    @beartype
    def add(self, concept: Concept, *, max_chars: int = 1024) -> None:
        """Embed and index one concept."""
        embedder = self._load()
        title = concept.title or _stem(concept)
        chunks = chunk_markdown(concept.body, max_chars=max_chars) or [concept.body]
        for chunk in chunks:
            text = f"{title}\n{chunk}"
            vector = embedder.embed_query(text)  # type: ignore[attr-defined]
            self._chunks.append(_Chunk(concept=concept, text=chunk, title=title))
            self._vectors.append([float(x) for x in vector])

    @classmethod
    @beartype
    def build(
        cls,
        concepts: Iterable[Concept],
        *,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
        max_chars: int = 1024,
    ) -> SemanticIndex:
        """Build a semantic index from concepts."""
        index = cls(model_name=model_name)
        for concept in concepts:
            index.add(concept, max_chars=max_chars)
        return index

    @beartype
    def search(self, query: str, *, top_k: int = 10) -> list[SearchHit]:
        """Rank chunks by cosine similarity."""
        if not self._chunks:
            return []
        embedder = self._load()
        query_vec = embedder.embed_query(query)  # type: ignore[attr-defined]
        query_norm = math.sqrt(sum(v * v for v in query_vec))
        scored: list[tuple[_Chunk, float]] = []
        for chunk, vector in zip(self._chunks, self._vectors, strict=True):
            vector_norm = math.sqrt(sum(v * v for v in vector))
            denominator = query_norm * vector_norm
            dot = sum(a * b for a, b in zip(query_vec, vector, strict=True))
            score = dot / denominator if denominator else 0.0
            scored.append((chunk, score))
        scored.sort(key=lambda pair: (-pair[1], pair[0].title))
        hits: list[SearchHit] = []
        for chunk, score in scored[:top_k]:
            hits.append(
                SearchHit(
                    concept=chunk.concept,
                    score=score,
                    channel="semantic",
                    title=chunk.title,
                    snippet=_snippet(chunk.text, tokenize(query)),
                    source=_source_of(chunk.concept),
                )
            )
        return hits


# ---------------------------------------------------------------------------
# Fusion
# ---------------------------------------------------------------------------


@beartype
def _rrf(
    lexical: list[SearchHit],
    semantic: list[SearchHit],
    *,
    lexical_weight: float,
    semantic_weight: float,
) -> list[SearchHit]:
    scores: dict[int, float] = {}
    representatives: dict[int, SearchHit] = {}
    channels: dict[int, set[str]] = {}

    def accumulate(hits: list[SearchHit], weight: float, name: str) -> None:
        for rank, hit in enumerate(hits, start=1):
            key = id(hit.concept)
            scores[key] = scores.get(key, 0.0) + weight / (RRF_K + rank)
            representatives.setdefault(key, hit)
            channels.setdefault(key, set()).add(name)

    accumulate(lexical, lexical_weight, "lexical")
    accumulate(semantic, semantic_weight, "semantic")
    ordered = sorted(scores, key=lambda k: (-scores[k], str(representatives[k].path)))
    hits: list[SearchHit] = []
    for key in ordered:
        base = representatives[key]
        channel_set = channels[key]
        channel: Channel = (
            "both"
            if len(channel_set) > 1
            else ("lexical" if "lexical" in channel_set else "semantic")
        )
        hits.append(
            SearchHit(
                concept=base.concept,
                score=scores[key],
                channel=channel,
                title=base.title,
                snippet=base.snippet,
                source=base.source,
            )
        )
    return hits


@beartype
def search(
    concepts: Iterable[Concept],
    query: str,
    *,
    top_k: int = 10,
    semantic: bool = False,
    lexical_weight: float = DEFAULT_LEXICAL_WEIGHT,
    semantic_weight: float = DEFAULT_SEMANTIC_WEIGHT,
    model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
) -> list[SearchHit]:
    """Search concepts with lexical and optional semantic retrieval.

    Args:
        concepts: Concepts to search.
        query: Free-text query.
        top_k: Maximum number of hits.
        semantic: Enable the semantic channel.
        lexical_weight: RRF weight for the lexical channel.
        semantic_weight: RRF weight for the semantic channel.
        model_name: Sentence-transformers model identifier.

    Returns:
        Fused, deduplicated hits (one per concept), sorted by score.

    Raises:
        SemanticUnavailable: If ``semantic`` is requested but the optional
            dependencies are missing.
    """
    materialized = list(concepts)
    lexical_index = BM25Index.build(materialized)
    lexical_hits = lexical_index.search(query, top_k=max(top_k * 4, 20))
    if not semantic:
        return _dedupe_by_concept(lexical_hits)[:top_k]

    semantic_index = SemanticIndex.build(materialized, model_name=model_name)
    semantic_hits = semantic_index.search(query, top_k=max(top_k * 4, 20))
    return fuse_hits(
        lexical_hits,
        semantic_hits,
        lexical_weight=lexical_weight,
        semantic_weight=semantic_weight,
        top_k=top_k,
    )


@beartype
def _dedupe_by_concept(hits: list[SearchHit]) -> list[SearchHit]:
    seen: set[int] = set()
    result: list[SearchHit] = []
    for hit in hits:
        key = id(hit.concept)
        if key in seen:
            continue
        seen.add(key)
        result.append(hit)
    return result


@beartype
def fuse_hits(
    lexical: list[SearchHit],
    semantic: list[SearchHit],
    *,
    lexical_weight: float = DEFAULT_LEXICAL_WEIGHT,
    semantic_weight: float = DEFAULT_SEMANTIC_WEIGHT,
    top_k: int = 10,
) -> list[SearchHit]:
    """Fuse lexical and semantic hits with weighted RRF and dedupe by concept."""
    fused = _rrf(
        lexical,
        semantic,
        lexical_weight=lexical_weight,
        semantic_weight=semantic_weight,
    )
    return _dedupe_by_concept(fused)[:top_k]


# ---------------------------------------------------------------------------
# Grouping
# ---------------------------------------------------------------------------


def group_hits(
    hits: list[SearchHit], *, group_by: Literal["concept", "source", "folder"]
) -> dict[str, list[SearchHit]]:
    """Project scored hits into groups before final shaping.

    Args:
        hits: Fused hits.
        group_by: Grouping dimension.

    Returns:
        Ordered mapping group key → member hits (representative first).
    """
    groups: dict[str, list[SearchHit]] = {}
    for hit in hits:
        if group_by == "concept":
            key = hit.path or hit.title
        elif group_by == "source":
            key = hit.source or hit.path or hit.title
        else:
            path = PurePosixPath(hit.path)
            key = path.parent.as_posix() if str(path.parent) not in {"", "."} else "."
        groups.setdefault(key, []).append(hit)
    return groups


__all__ = [
    "BM25Index",
    "Channel",
    "RRF_K",
    "SearchHit",
    "SemanticIndex",
    "SemanticUnavailable",
    "group_hits",
    "search",
    "tokenize",
]
