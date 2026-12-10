---
type: Source
title: embeddings.py
description: Source file src/okfoo/embeddings.py (python).
resource: /src/okfoo/embeddings.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /src/okfoo/embeddings.py
  title: src/okfoo/embeddings.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: 5cf2ca16f15c1e312a6537da450c28f889f5187bb09617f3945cbeab02c8ed49
okf_id: okf_fa06408f0fa312564a40f1930d4c6541
---

# Overview

Auto-generated concept for `src/okfoo/embeddings.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/embeddings.py` |
| Bytes | 4948 |
| Lines | 164 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `Embedder` | 27 |
| method | `Embedder.name` | 31 |
| method | `Embedder.dimension` | 36 |
| method | `Embedder.embed_query` | 40 |
| method | `Embedder.embed_documents` | 44 |
| function | `_normalize` | 50 |
| class | `HashingEmbedder` | 58 |
| method | `HashingEmbedder.__init__` | 66 |
| method | `HashingEmbedder.name` | 73 |
| method | `HashingEmbedder.dimension` | 77 |
| method | `HashingEmbedder._embed` | 81 |
| method | `HashingEmbedder.embed_query` | 93 |
| method | `HashingEmbedder.embed_documents` | 96 |
| class | `SentenceTransformerEmbedder` | 100 |
| method | `SentenceTransformerEmbedder.__init__` | 103 |
| method | `SentenceTransformerEmbedder.name` | 117 |
| method | `SentenceTransformerEmbedder.dimension` | 121 |
| method | `SentenceTransformerEmbedder.embed_query` | 124 |
| method | `SentenceTransformerEmbedder.embed_documents` | 128 |
| function | `get_embedder` | 134 |

## API Documentation

````text
[module] embeddings

Pluggable text embedders.

Two implementations ship with okfoo:

* :class:`HashingEmbedder` — deterministic, dependency-free feature hashing.
  It is not *semantic*; it is an offline fallback that makes the vector
  pipeline testable and usable without a model download.
* :class:`SentenceTransformerEmbedder` — real MiniLM-style embeddings when the
  optional ``sentence-transformers`` extra is installed.

[class] Embedder

Minimal embedding interface used by the vector store.

[method] Embedder.name

Stable identifier recorded in the index metadata.

[method] Embedder.dimension

Vector dimension.

[method] Embedder.embed_query

Embed a single query.

[method] Embedder.embed_documents

Embed a batch of documents.

[class] HashingEmbedder

Deterministic feature-hashing embedder (offline fallback).

Tokens (including identifier sub-words) are hashed into a fixed number of
buckets and L2-normalized. This captures lexical overlap, not meaning; it
exists so the vector pipeline works with no model and in CI.

[class] SentenceTransformerEmbedder

Embedder backed by ``sentence-transformers`` (optional).

[function] get_embedder

Resolve an embedder by name.

Args:
    kind: ``auto`` (MiniLM when available, else hashing), ``minilm``
        (sentence-transformers), or ``hash`` (offline fallback).
    model_name: Sentence-transformers model identifier.

Returns:
    An :class:`Embedder`.
````

## Content

Excerpt of `src/okfoo/embeddings.py` (captured at generation).

```python
"""Pluggable text embedders.

Two implementations ship with okfoo:

* :class:`HashingEmbedder` — deterministic, dependency-free feature hashing.
  It is not *semantic*; it is an offline fallback that makes the vector
  pipeline testable and usable without a model download.
* :class:`SentenceTransformerEmbedder` — real MiniLM-style embeddings when the
  optional ``sentence-transformers`` extra is installed.
"""

from __future__ import annotations

import hashlib
import math
from typing import Protocol, runtime_checkable

from beartype import beartype

from okfoo.search import tokenize

DEFAULT_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
DEFAULT_HASH_DIMENSION = 384


@runtime_checkable
class Embedder(Protocol):
    """Minimal embedding interface used by the vector store."""

    @property
    def name(self) -> str:
        """Stable identifier recorded in the index metadata."""
        ...

    @property
    def dimension(self) -> int:
        """Vector dimension."""
        ...

    def embed_query(self, text: str) -> list[float]:
        """Embed a single query."""
        ...

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """Embed a batch of documents."""
        ...


@beartype
def _normalize(vector: list[float]) -> list[float]:
    norm = math.sqrt(sum(value * value for value in vector))
    if norm == 0.0:
        return vector
    return [value / norm for value in vector]


@beartype
class HashingEmbedder:
    """Deterministic feature-hashing embedder (offline fallback).

    Tokens (including identifier sub-words) are hashed into a fixed number of
    buckets and L2-normalized. This captures lexical overlap, not meaning; it
    exists so the vector pipeline works with no model and in CI.
    """

    def __init__(
        self, name: str = "hash-384", dimension: int = DEFAULT_HASH_DIMENSION
    ) -> None:
        self._name = name
        self._dimension = dimension

    @property
    def name(self) -> str:
        return self._name

    @property
    def dimension(self) -> int:
        return self._dimension

    @beartype
    def _embed(self, text: str) -> list[float]:
        vector = [0.0] * self._dimension
        tokens = tokenize(text)
        if not tokens:
            return vector
        for token in tokens:
            digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
            index = int.from_bytes(digest[:4], "little") % self._dimension
            sign = 1.0 if digest[4] & 1 else -1.0
            vector[index] += sign
        return _normalize(vector)

    def embed_query(self, text: str) -> list[float]:
        return self._embed(text)

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._embed(text) for text in texts]


class SentenceTransformerEmbedder:
    """Embedder backed by ``sentence-transformers`` (optional)."""

    def __init__(self, model_name: str = DEFAULT_MODEL) -> None:
        try:
            from sentence_transformers import SentenceTransformer  # type: ignore[import-not-found]
        except ImportError as exc:  # pragma: no cover - depends on extra
            raise ImportError(
                "semantic embeddings need the 'semantic' extra: "
                "pip install 'okfoo[semantic]'"
            ) from exc
        self._model = SentenceTransformer(model_name)
        self._name = model_name
        dimension = self._model.get_sentence_embedding_dimension()
        self._dimension = int(dimension) if dimension else 0

    @property
    def name(self) -> str:
        return self._name

    @property
    def dimension(self) -> int:
        return self._dimension

    def embed_query(self, text: str) -> list[float]:
        vector = self._model.encode(text, normalize_embeddings=True)
        return [float(x) for x in vector]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        vectors = self._model.encode(texts, normalize_embeddings=True)
        return [[float(x) for x in vector] for vector in vectors]


@beartype
def get_embedder(kind: str = "auto", *, model_name: str = DEFAULT_MODEL) -> Embedder:
    """Resolve an embedder by name.

    Args:
        kind: ``auto`` (MiniLM when available, else hashing), ``minilm``
            (sentence-transformers), or ``hash`` (offline fallback).
        model_name: Sentence-transformers model identifier.

    Returns:
        An :class:`Embedder`.
    """
    if kind == "hash":
        return HashingEmbedder()
    if kind == "minilm":
        return SentenceTransformerEmbedder(model_name)
    if kind != "auto":
        raise ValueError(f"unknown embedder {kind!r}")
    try:
        return SentenceTransformerEmbedder(model_name)
    except ImportError:
        return HashingEmbedder()


__all__ = [
    "DEFAULT_HASH_DIMENSION",
    "DEFAULT_MODEL",
    "Embedder",
    "HashingEmbedder",
    "SentenceTransformerEmbedder",
    "get_embedder",
]
```
