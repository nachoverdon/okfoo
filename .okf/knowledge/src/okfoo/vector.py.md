---
type: Source
title: vector.py
description: Source file src/okfoo/vector.py (python).
resource: /src/okfoo/vector.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /src/okfoo/vector.py
  title: src/okfoo/vector.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: 90e900f7bb584ea65ef8b4b84aed42814d394e2edc1acbc4005750f6ac89d7f9
okf_id: okf_a3f59cdc5b80f1c5e88472db4ae715ab
---

# Overview

Auto-generated concept for `src/okfoo/vector.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/vector.py` |
| Bytes | 11429 |
| Lines | 361 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `VectorIndexError` | 30 |
| class | `VectorItem` | 35 |
| class | `VectorStore` | 47 |
| method | `VectorStore.size` | 57 |
| method | `VectorStore.add` | 62 |
| method | `VectorStore.search_vector` | 66 |
| method | `VectorStore.search_text` | 86 |
| method | `VectorStore.save` | 93 |
| method | `VectorStore.load` | 120 |
| function | `_content_hash` | 166 |
| function | `build_store` | 171 |
| function | `build_and_save` | 258 |
| function | `_snippet_of` | 273 |
| function | `search_hits` | 287 |
| function | `status` | 333 |

## API Documentation

````text
[module] vector

Persistent vector index over concept chunks.

A small JSON-backed store (no C extension required) that persists embeddings,
metadata and the source text of each chunk. It is intentionally simple and
reproducible: exact cosine scan, deterministic tie-breaks, and an explicit
format version so a stale index fails loudly instead of ranking wrongly.

[class] VectorIndexError

Raised when an index is missing, corrupt or from another format.

[class] VectorItem

One embedded chunk.

[class] VectorStore

In-memory vector store with JSON persistence.

[method] VectorStore.size

Number of indexed chunks.

[method] VectorStore.search_vector

Exact cosine search over normalized vectors.

[method] VectorStore.search_text

Embed ``query`` and search the store.

[method] VectorStore.save

Persist the store atomically.

[method] VectorStore.load

Load a store, rejecting unknown formats.

Raises:
    VectorIndexError: If the file is missing, corrupt, or from an
        incompatible format version.

[function] build_store

Embed concept chunks into a store, optionally reusing vectors.

When ``previous`` is compatible (same embedder name), chunks whose content
hash is unchanged keep their existing vector, so an incremental rebuild
only embeds new or changed chunks.

Args:
    concepts: Concepts to index.
    embedder: Embedding backend.
    max_chars: Soft chunk size.
    batch_size: Documents per embedder call.
    previous: Optional prior store to reuse vectors from.

Returns:
    A populated :class:`VectorStore`.

[function] build_and_save

Build a store and persist it to ``path``.

[function] search_hits

Convert a persisted vector search into deduplicated :class:`SearchHit`s.

Args:
    store: Loaded vector store.
    embedder: Embedder matching the store's model.
    query: Free-text query.
    concepts_by_id: Map from ``concept_id`` to the loaded concept.
    top_k: Maximum hits.

Returns:
    One hit per concept, highest score first.

[function] status

Return index metadata without loading vectors into the caller.

Raises:
    VectorIndexError: If the index is missing or incompatible.
````

## Content

Excerpt of `src/okfoo/vector.py` (captured at generation).

```python
"""Persistent vector index over concept chunks.

A small JSON-backed store (no C extension required) that persists embeddings,
metadata and the source text of each chunk. It is intentionally simple and
reproducible: exact cosine scan, deterministic tie-breaks, and an explicit
format version so a stale index fails loudly instead of ranking wrongly.
"""

from __future__ import annotations

import hashlib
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
    content_hash: str = ""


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
                    "content_hash": item.content_hash,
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
                    content_hash=str(raw.get("content_hash", "")),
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
def _content_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@beartype
def build_store(
    concepts: list[Concept],
    embedder: Embedder,
    *,
    max_chars: int = 1024,
    batch_size: int = 32,
    previous: VectorStore | None = None,
) -> VectorStore:
    """Embed concept chunks into a store, optionally reusing vectors.

    When ``previous`` is compatible (same embedder name), chunks whose content
    hash is unchanged keep their existing vector, so an incremental rebuild
    only embeds new or changed chunks.

    Args:
        concepts: Concepts to index.
        embedder: Embedding backend.
        max_chars: Soft chunk size.
        batch_size: Documents per embedder call.
        previous: Optional prior store to reuse vectors from.

    Returns:
        A populated :class:`VectorStore`.
    """
    store = VectorStore(
        embedder_name=embedder.name,
        dimension=embedder.dimension,
        built_at=datetime.now(UTC).replace(microsecond=0).isoformat(),
    )
    reusable: dict[str, VectorItem] = {}
    if previous is not None and previous.embedder_name == embedder.name:
        reusable = {item.key: item for item in previous.items}

    entries: list[dict[str, Any]] = []
    to_embed: list[int] = []
    for concept in concepts:
        concept_id = concept.concept_id or ""
        title = concept.title or (concept.path.stem if concept.path else concept.type)
        chunks = chunk_markdown(concept.body, max_chars=max_chars) or [concept.body]
        for index, chunk in enumerate(chunks, start=1):
            key = f"{concept_id}#{index}"
            text = f"{title}\n{concept.description or ''}\n{chunk}"
            digest = _content_hash(text)
            prior = reusable.get(key)
            if (
                prior is not None
                and prior.content_hash == digest
                and len(prior.vector) == embedder.dimension
            ):
                vector = prior.vector
            else:
                vector = None
                to_embed.append(len(entries))
            entries.append(
                {
                    "key": key,
                    "concept_id": concept_id,
                    "title": title,
                    "text": text,
                    "vector": vector,
                    "content_hash": digest,
                }
            )

    for start in range(0, len(to_embed), batch_size):
        indices = to_embed[start : start + batch_size]
        vectors = embedder.embed_documents([entries[i]["text"] for i in indices])
        for index, vector in zip(indices, vectors, strict=True):
            entries[index]["vector"] = vector

    for entry in entries:
        store.add(
            VectorItem(
                key=entry["key"],
                concept_id=entry["concept_id"],
                title=entry["title"],
                text=entry["text"],
                vector=entry["vector"] or [],
                content_hash=entry["content_hash"],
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
    previous: VectorStore | None = None,
) -> VectorStore:
    """Build a store and persist it to ``path``."""
    store = build_store(concepts, embedder, max_chars=max_chars, previous=previous)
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
```
