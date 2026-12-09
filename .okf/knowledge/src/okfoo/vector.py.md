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
```
