"""Persistent vector index over concept chunks.

A small JSON-backed store (no C extension required) that persists embeddings,
metadata and the source text of each chunk. It is intentionally simple and
reproducible: exact cosine scan, deterministic tie-breaks, and an explicit
format version so a stale index fails loudly instead of ranking wrongly.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from beartype import beartype

from okfoo.embeddings import Embedder
from okfoo.importer import chunk_markdown
from okfoo.search import SearchHit, tokenize
from okfoo.spec import Concept

INDEX_FORMAT_VERSION = 1
DEFAULT_INDEX_PATH = Path(".okf/knowledge/.okfoo/vector.json")


class VectorIndexError(RuntimeError):
    """Raised when an index is missing, corrupt or from another format."""


@dataclass
class VectorItem:
    """One embedded chunk."""

    key: str
    concept_id: str
    title: str
    text: str
    vector: list[float]


@dataclass
class VectorStore:
    """In-memory vector store with JSON persistence."""

    items: list[VectorItem] = field(default_factory=list)
    embedder_name: str = ""
    dimension: int = 0
    built_at: str = ""
    format_version: int = INDEX_FORMAT_VERSION

    @property
    def size(self) -> int:
        """Number of indexed chunks."""
        return len(self.items)

    @beartype
    def add(self, item: VectorItem) -> None:
        self.items.append(item)

    @beartype
    def search_vector(
        self, query: list[float], *, top_k: int = 10
    ) -> list[tuple[VectorItem, float]]:
        """Exact cosine search over normalized vectors."""
        if not self.items:
            return []
        query_norm = math.sqrt(sum(v * v for v in query))
        scored: list[tuple[VectorItem, float]] = []
        for item in self.items:
            if len(item.vector) != len(query):
                continue
            dot = sum(a * b for a, b in zip(item.vector, query, strict=True))
            item_norm = math.sqrt(sum(v * v for v in item.vector))
            denom = query_norm * item_norm
            score = dot / denom if denom else 0.0
            scored.append((item, score))
        scored.sort(key=lambda pair: (-pair[1], pair[0].key))
        return scored[:top_k]

    @beartype
    def search_text(
        self, embedder: Embedder, query: str, *, top_k: int = 10
    ) -> list[tuple[VectorItem, float]]:
        """Embed ``query`` and search the store."""
        return self.search_vector(embedder.embed_query(query), top_k=top_k)

    @beartype
    def save(self, path: Path) -> Path:
        """Persist the store atomically."""
        payload = {
            "format_version": self.format_version,
            "embedder": self.embedder_name,
            "dimension": self.dimension,
            "built_at": self.built_at,
            "items": [
                {
                    "key": item.key,
                    "concept_id": item.concept_id,
                    "title": item.title,
                    "text": item.text,
                    "vector": item.vector,
                }
                for item in self.items
            ],
        }
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + ".tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        tmp.replace(path)
        return path

    @classmethod
    @beartype
    def load(cls, path: Path) -> VectorStore:
        """Load a store, rejecting unknown formats.

        Raises:
            VectorIndexError: If the file is missing, corrupt, or from an
                incompatible format version.
        """
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise VectorIndexError(f"cannot read vector index {path}: {exc}") from exc
        if not isinstance(payload, dict):
            raise VectorIndexError(f"{path}: not a vector index")
        version = payload.get("format_version")
        if version != INDEX_FORMAT_VERSION:
            raise VectorIndexError(
                f"{path}: index format {version!r} is incompatible with "
                f"version {INDEX_FORMAT_VERSION}; run 'okfoo vector rebuild'"
            )
        items: list[VectorItem] = []
        for raw in payload.get("items", []):
            if not isinstance(raw, dict):
                continue
            vector = raw.get("vector")
            if not isinstance(vector, list):
                continue
            items.append(
                VectorItem(
                    key=str(raw.get("key", "")),
                    concept_id=str(raw.get("concept_id", "")),
                    title=str(raw.get("title", "")),
                    text=str(raw.get("text", "")),
                    vector=[float(v) for v in vector],
                )
            )
        return cls(
            items=items,
            embedder_name=str(payload.get("embedder", "")),
            dimension=int(payload.get("dimension", 0)),
            built_at=str(payload.get("built_at", "")),
            format_version=INDEX_FORMAT_VERSION,
        )


@beartype
def build_store(
    concepts: list[Concept],
    embedder: Embedder,
    *,
    max_chars: int = 1024,
    batch_size: int = 32,
) -> VectorStore:
    """Embed all concept chunks into a new store.

    Args:
        concepts: Concepts to index.
        embedder: Embedding backend.
        max_chars: Soft chunk size.
        batch_size: Documents per embedder call.

    Returns:
        A populated :class:`VectorStore`.
    """
    store = VectorStore(
        embedder_name=embedder.name,
        dimension=embedder.dimension,
        built_at=datetime.now(UTC).replace(microsecond=0).isoformat(),
    )
    pending: list[tuple[str, str, str, str]] = []
    for concept in concepts:
        concept_id = concept.concept_id or ""
        title = concept.title or (concept.path.stem if concept.path else concept.type)
        chunks = chunk_markdown(concept.body, max_chars=max_chars) or [concept.body]
        for index, chunk in enumerate(chunks, start=1):
            key = f"{concept_id}#{index}"
            text = f"{title}\n{concept.description or ''}\n{chunk}"
            pending.append((key, concept_id, title, text))

    for start in range(0, len(pending), batch_size):
        batch = pending[start : start + batch_size]
        vectors = embedder.embed_documents([item[3] for item in batch])
        for (key, concept_id, title, text), vector in zip(batch, vectors, strict=True):
            store.add(
                VectorItem(
                    key=key,
                    concept_id=concept_id,
                    title=title,
                    text=text,
                    vector=vector,
                )
            )
    if store.dimension == 0 and store.items:
        store.dimension = len(store.items[0].vector)
    return store


@beartype
def build_and_save(
    concepts: list[Concept],
    embedder: Embedder,
    path: Path,
    *,
    max_chars: int = 1024,
) -> VectorStore:
    """Build a store and persist it to ``path``."""
    store = build_store(concepts, embedder, max_chars=max_chars)
    store.save(path)
    return store


@beartype
def _snippet_of(text: str, query: str, *, width: int = 160) -> str:
    lowered = text.lower()
    position = -1
    for token in tokenize(query):
        position = lowered.find(token.lower())
        if position >= 0:
            break
    if position < 0:
        return text[:width].strip()
    start = max(0, position - width // 3)
    return text[start : start + width].strip()


@beartype
def search_hits(
    store: VectorStore,
    embedder: Embedder,
    query: str,
    concepts_by_id: dict[str, Concept],
    *,
    top_k: int = 10,
) -> list[SearchHit]:
    """Convert a persisted vector search into deduplicated :class:`SearchHit`s.

    Args:
        store: Loaded vector store.
        embedder: Embedder matching the store's model.
        query: Free-text query.
        concepts_by_id: Map from ``concept_id`` to the loaded concept.
        top_k: Maximum hits.

    Returns:
        One hit per concept, highest score first.
    """
    scored = store.search_text(embedder, query, top_k=max(top_k * 4, 20))
    hits: list[SearchHit] = []
    seen: set[str] = set()
    for item, score in scored:
        if item.concept_id in seen:
            continue
        concept = concepts_by_id.get(item.concept_id)
        if concept is None:
            continue
        seen.add(item.concept_id)
        hits.append(
            SearchHit(
                concept=concept,
                score=score,
                channel="semantic",
                title=item.title,
                snippet=_snippet_of(item.text, query),
                source=item.concept_id,
            )
        )
        if len(hits) >= top_k:
            break
    return hits


@beartype
def status(path: Path) -> dict[str, Any]:
    """Return index metadata without loading vectors into the caller.

    Raises:
        VectorIndexError: If the index is missing or incompatible.
    """
    store = VectorStore.load(path)
    return {
        "path": str(path),
        "format_version": store.format_version,
        "embedder": store.embedder_name,
        "dimension": store.dimension,
        "chunks": store.size,
        "concepts": len({item.concept_id for item in store.items}),
        "built_at": store.built_at,
    }


__all__ = [
    "DEFAULT_INDEX_PATH",
    "INDEX_FORMAT_VERSION",
    "VectorIndexError",
    "VectorItem",
    "VectorStore",
    "build_and_save",
    "build_store",
    "search_hits",
    "status",
]
