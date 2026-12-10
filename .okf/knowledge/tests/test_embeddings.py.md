---
type: Source
title: test_embeddings.py
description: Source file tests/test_embeddings.py (python).
resource: /tests/test_embeddings.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /tests/test_embeddings.py
  title: tests/test_embeddings.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: 1734a1b313258201f5d1f5f80dc7aae1270508becac0ad96a8caa9d0aa9dc31b
okf_id: okf_aba8fe33488f02aeb3bd3c86907c983b
---

# Overview

Auto-generated concept for `tests/test_embeddings.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_embeddings.py` |
| Bytes | 1996 |
| Lines | 65 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `_FakeModel` | 17 |
| method | `_FakeModel.__init__` | 18 |
| method | `_FakeModel.get_sentence_embedding_dimension` | 21 |
| method | `_FakeModel.encode` | 24 |
| function | `test_sentence_transformer_adapter` | 31 |
| function | `test_get_embedder_minilm` | 43 |
| function | `test_get_embedder_auto_falls_back_to_hash` | 51 |
| function | `test_get_embedder_minilm_missing_raises` | 57 |
| function | `test_get_embedder_unknown` | 63 |

## API Documentation

````text
[module] test_embeddings

Tests for embedder selection and the sentence-transformers adapter.
````

## Content

Excerpt of `tests/test_embeddings.py` (captured at generation).

```python
"""Tests for embedder selection and the sentence-transformers adapter."""

from __future__ import annotations

import sys
import types

import pytest

from okfoo.embeddings import (
    HashingEmbedder,
    SentenceTransformerEmbedder,
    get_embedder,
)


class _FakeModel:
    def __init__(self, _name: str) -> None:
        pass

    def get_sentence_embedding_dimension(self) -> int:
        return 3

    def encode(self, texts, normalize_embeddings: bool = True):
        assert normalize_embeddings is True
        if isinstance(texts, str):
            return [1.0, 0.0, 0.0]
        return [[1.0, 0.0, 0.0] for _ in texts]


def test_sentence_transformer_adapter(monkeypatch) -> None:
    module = types.ModuleType("sentence_transformers")
    module.SentenceTransformer = _FakeModel
    monkeypatch.setitem(sys.modules, "sentence_transformers", module)

    embedder = SentenceTransformerEmbedder("fake-model")
    assert embedder.name == "fake-model"
    assert embedder.dimension == 3
    assert embedder.embed_query("x") == [1.0, 0.0, 0.0]
    assert embedder.embed_documents(["a", "b"]) == [[1.0, 0.0, 0.0], [1.0, 0.0, 0.0]]


def test_get_embedder_minilm(monkeypatch) -> None:
    module = types.ModuleType("sentence_transformers")
    module.SentenceTransformer = _FakeModel
    monkeypatch.setitem(sys.modules, "sentence_transformers", module)
    embedder = get_embedder("minilm")
    assert isinstance(embedder, SentenceTransformerEmbedder)


def test_get_embedder_auto_falls_back_to_hash(monkeypatch) -> None:
    monkeypatch.setitem(sys.modules, "sentence_transformers", None)
    embedder = get_embedder("auto")
    assert isinstance(embedder, HashingEmbedder)


def test_get_embedder_minilm_missing_raises(monkeypatch) -> None:
    monkeypatch.setitem(sys.modules, "sentence_transformers", None)
    with pytest.raises(ImportError):
        get_embedder("minilm")


def test_get_embedder_unknown() -> None:
    with pytest.raises(ValueError):
        get_embedder("nope")
```
