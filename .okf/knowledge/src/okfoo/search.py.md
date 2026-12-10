---
type: Source
title: search.py
description: Source file src/okfoo/search.py (python).
resource: /src/okfoo/search.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T10:21:25+00:00'
sources:
- id: source
  resource: /src/okfoo/search.py
  title: src/okfoo/search.py
  last_modified: '2026-12-10T10:21:25+00:00'
x-okfoo-source-hash: 71ff314964ed6c48fb0276030eaee598788531bf5b27b3041d96894127c36579
okf_id: okf_20e786a9ff5f30f7f64c594d78a17a0a
---

# Overview

Auto-generated concept for `src/okfoo/search.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/search.py` |
| Bytes | 20856 |
| Lines | 666 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `tokenize` | 84 |
| function | `_cjk_bigrams` | 112 |
| class | `SearchHit` | 120 |
| method | `SearchHit.path` | 131 |
| class | `_Chunk` | 139 |
| function | `_concept_key` | 146 |
| class | `BM25Index` | 162 |
| method | `BM25Index.add` | 174 |
| method | `BM25Index.build` | 194 |
| method | `BM25Index.size` | 202 |
| method | `BM25Index.to_dict` | 207 |
| method | `BM25Index.save` | 230 |
| method | `BM25Index._from_dict` | 240 |
| method | `BM25Index.load_or_build` | 278 |
| method | `BM25Index.search` | 318 |
| function | `_stem` | 364 |
| function | `_source_of` | 371 |
| function | `_snippet` | 378 |
| class | `SemanticUnavailable` | 396 |
| class | `SemanticIndex` | 401 |
| method | `SemanticIndex._load` | 412 |
| method | `SemanticIndex.add` | 430 |
| method | `SemanticIndex.build` | 443 |
| method | `SemanticIndex.search` | 458 |
| function | `_rrf` | 494 |
| function | `search` | 538 |
| function | `_dedupe_by_concept` | 595 |
| function | `fuse_hits` | 608 |
| function | `group_hits` | 631 |

## API Documentation

````text
[module] search

Search an OKF bundle.

Implements the retrieval side of ``superops-team/okf`` in Python:

* BM25 lexical search with identifier sub-word and CJK-bigram tokenization,
* heading-aware chunking for long bodies,
* optional semantic search when ``sentence-transformers``/``numpy`` are
  installed, and
* weighted Reciprocal Rank Fusion (RRF) of the two channels.

The lexical channel is always available; the semantic channel degrades to a
warning when its optional dependencies are missing.

[function] tokenize

Tokenize text for BM25.

Splits identifiers into sub-words (``okf_semantic_search`` →
``okf``/``semantic``/``search``) and CJK runs into overlapping bigrams,
with no dictionary dependency.

Args:
    text: Raw text.

Returns:
    Lower-cased tokens.

[class] SearchHit

One search result.

[method] SearchHit.path

Bundle-relative concept path.

[function] _concept_key

Hash the concept identities and text used to build a BM25 index.

[class] BM25Index

In-memory BM25 index over concept chunks.

[method] BM25Index.add

Index one concept, splitting long bodies on headings.

[method] BM25Index.build

Build an index from concepts.

[method] BM25Index.size

Number of indexed chunks.

[method] BM25Index.to_dict

Serialise the index (without its cache key).

[method] BM25Index.save

Persist the index atomically with its cache key.

[method] BM25Index.load_or_build

Load a cached index when the concept set is unchanged, else rebuild.

Args:
    concepts: Concepts to index.
    path: Cache file.
    max_chars: Soft chunk size used when rebuilding.

Returns:
    A loaded or freshly built :class:`BM25Index`.

[method] BM25Index.search

Rank chunks against a query.

Args:
    query: Free-text query.
    top_k: Maximum number of hits.

Returns:
    Hits sorted by descending BM25 score.

[class] SemanticUnavailable

Raised when semantic search dependencies or a model are unavailable.

[class] SemanticIndex

Optional embedding index backed by ``sentence-transformers`` or a
caller-provided :class:`~okfoo.embeddings.Embedder`.

[method] SemanticIndex.add

Embed and index one concept.

[method] SemanticIndex.build

Build a semantic index from concepts.

[method] SemanticIndex.search

Rank chunks by cosine similarity.

[function] search

Search concepts with lexical and optional semantic retrieval.

Args:
    concepts: Concepts to search.
    query: Free-text query.
    top_k: Maximum number of hits.
    semantic: Enable the semantic channel.
    lexical_weight: RRF weight for the lexical channel.
    semantic_weight: RRF weight for the semantic channel.
    model_name: Sentence-transformers model identifier.
    cache_path: Optional persistent BM25 cache file.
    semantic_embedder: Optional pre-constructed embedder for the semantic
        channel (for example an ONNX or hashing backend).

Returns:
    Fused, deduplicated hits (one per concept), sorted by score.

Raises:
    SemanticUnavailable: If ``semantic`` is requested but the optional
        dependencies are missing.

[function] fuse_hits

Fuse lexical and semantic hits with weighted RRF and dedupe by concept.

[function] group_hits

Project scored hits into groups before final shaping.

Args:
    hits: Fused hits.
    group_by: Grouping dimension.

Returns:
    Ordered mapping group key → member hits (representative first).
````

## Content

Excerpt of `src/okfoo/search.py` (captured at generation).

```python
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

import hashlib
import json
import math
import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Literal

from beartype import beartype

from okfoo.importer import chunk_markdown
from okfoo.spec import Concept

Channel = Literal["lexical", "semantic", "both"]

_CAMEL_RE = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")
_SPLIT_RE = re.compile(r"[^0-9A-Za-z\u4e00-\u9fff]+")
_CJK_RE = re.compile(r"[\u4e00-\u9fff]")

RRF_K = 60
BM25_CACHE_VERSION = 1
DEFAULT_LEXICAL_WEIGHT = 0.5
DEFAULT_SEMANTIC_WEIGHT = 0.5

#: Small English stop-word set; BM25 otherwise lets "how do I a" dominate.
_STOPWORDS: frozenset[str] = frozenset(
    {
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
        "do",
        "does",
        "for",
        "from",
        "how",
        "i",
        "in",
        "is",
        "it",
        "of",
        "on",
        "or",
        "that",
        "the",
        "this",
        "to",
        "was",
        "were",
        "what",
        "when",
        "where",
        "which",
        "who",
        "why",
        "with",
    }
)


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
        tokens.extend(
            part.lower() for part in parts if part and part.lower() not in _STOPWORDS
        )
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


@beartype
def _concept_key(concepts: Iterable[Concept]) -> str:
    """Hash the concept identities and text used to build a BM25 index."""
    digest = hashlib.sha256()
    for concept in sorted(concepts, key=lambda c: c.concept_id or ""):
        digest.update((concept.concept_id or "").encode("utf-8"))
        digest.update(b"\0")
        digest.update((concept.title or "").encode("utf-8"))
        digest.update(b"\0")
        digest.update((concept.description or "").encode("utf-8"))
        digest.update(b"\0")
        digest.update(concept.body.encode("utf-8"))
        digest.update(b"\0")
    return digest.hexdigest()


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
    def to_dict(self) -> dict[str, object]:
        """Serialise the index (without its cache key)."""
        return {
            "version": BM25_CACHE_VERSION,
            "k1": self.k1,
            "b": self.b,
            "avg_length": self._avg_length,
            "df": dict(self._df),
            "chunks": [
                {
                    "concept_id": chunk.concept.concept_id or "",
                    "title": chunk.title,
                    "text": chunk.text,
                    "tf": dict(tf),
                    "length": length,
                }
                for chunk, tf, length in zip(
                    self._chunks, self._tf, self._lengths, strict=True
                )
            ],
        }

    @beartype
    def save(self, path: Path, *, key: str) -> None:
        """Persist the index atomically with its cache key."""
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {**self.to_dict(), "key": key}
        tmp = path.with_name(path.name + ".tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        tmp.replace(path)

    @classmethod
    @beartype
    def _from_dict(
        cls, data: dict[str, object], concepts_by_id: dict[str, Concept]
    ) -> BM25Index | None:
        if data.get("version") != BM25_CACHE_VERSION:
            return None
        raw_chunks = data.get("chunks")
        if not isinstance(raw_chunks, list):
            return None
        index = cls(
            k1=float(str(data.get("k1", 1.5))),
            b=float(str(data.get("b", 0.75))),
        )
        index._avg_length = float(str(data.get("avg_length", 0.0)))
        raw_df = data.get("df", {})
        if isinstance(raw_df, dict):
            index._df = Counter({str(k): int(v) for k, v in raw_df.items()})
        for raw in raw_chunks:
            if not isinstance(raw, dict):
                return None
            concept = concepts_by_id.get(str(raw.get("concept_id", "")))
            if concept is None:
                return None
            index._chunks.append(
                _Chunk(
                    concept=concept,
                    text=str(raw.get("text", "")),
                    title=str(raw.get("title", "")),
                )
            )
            raw_tf = raw.get("tf", {})
            if not isinstance(raw_tf, dict):
                return None
            index._tf.append(Counter({str(k): int(v) for k, v in raw_tf.items()}))
            index._lengths.append(int(raw.get("length", 0)))
        return index

    @classmethod
    @beartype
    def load_or_build(
        cls,
        concepts: Iterable[Concept],
        path: Path,
        *,
        max_chars: int = 1024,
    ) -> BM25Index:
        """Load a cached index when the concept set is unchanged, else rebuild.

        Args:
            concepts: Concepts to index.
            path: Cache file.
            max_chars: Soft chunk size used when rebuilding.

        Returns:
            A loaded or freshly built :class:`BM25Index`.
        """
        materialized = list(concepts)
        key = _concept_key(materialized)
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = None
        if isinstance(data, dict) and data.get("key") == key:
            concepts_by_id = {
                concept.concept_id: concept
                for concept in materialized
                if concept.concept_id is not None
            }
            loaded = cls._from_dict(data, concepts_by_id)
            if loaded is not None:
                return loaded
        index = cls.build(materialized, max_chars=max_chars)
        try:
            index.save(path, key=key)
        except OSError:
            pass
        return index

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
    """Optional embedding index backed by ``sentence-transformers`` or a
    caller-provided :class:`~okfoo.embeddings.Embedder`."""

    model_name: str = "sentence-transformers/all-MiniLM-L6-v2"
    provided: object | None = field(default=None, repr=False)
    _embedder: object | None = None
    _chunks: list[_Chunk] = field(default_factory=list)
    _vectors: list[list[float]] = field(default_factory=list)

    @beartype
    def _load(self) -> object:
        if self._embedder is not None:
            return self._embedder
        if self.provided is not None:
            self._embedder = self.provided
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
        embedder: object | None = None,
    ) -> SemanticIndex:
        """Build a semantic index from concepts."""
        index = cls(model_name=model_name, provided=embedder)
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
```
