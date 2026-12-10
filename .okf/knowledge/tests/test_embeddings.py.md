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
  at: '2026-12-10T10:21:25+00:00'
sources:
- id: source
  resource: /tests/test_embeddings.py
  title: tests/test_embeddings.py
  last_modified: '2026-12-10T10:21:25+00:00'
x-okfoo-source-hash: af92dde79363f46e1e9d112ac923bf3b4088de120114628e9461df760b792efd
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
| Bytes | 4351 |
| Lines | 137 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `_FakeModel` | 18 |
| method | `_FakeModel.__init__` | 19 |
| method | `_FakeModel.get_sentence_embedding_dimension` | 22 |
| method | `_FakeModel.encode` | 25 |
| function | `test_sentence_transformer_adapter` | 32 |
| function | `test_get_embedder_minilm` | 44 |
| function | `test_get_embedder_auto_falls_back_to_hash` | 52 |
| function | `test_get_embedder_onnx` | 60 |
| function | `test_onnx_embedder_missing_extra` | 64 |
| function | `_fake_onnx` | 72 |
| function | `test_onnx_embedder_fake_model` | 115 |
| function | `test_get_embedder_minilm_missing_raises` | 129 |
| function | `test_get_embedder_unknown` | 135 |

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
    OnnxMiniLmEmbedder,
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
    monkeypatch.setitem(sys.modules, "onnxruntime", None)
    monkeypatch.setitem(sys.modules, "tokenizers", None)
    monkeypatch.setitem(sys.modules, "sentence_transformers", None)
    embedder = get_embedder("auto")
    assert isinstance(embedder, HashingEmbedder)


def test_get_embedder_onnx() -> None:
    assert isinstance(get_embedder("onnx"), OnnxMiniLmEmbedder)


def test_onnx_embedder_missing_extra(tmp_path, monkeypatch) -> None:
    monkeypatch.setitem(sys.modules, "onnxruntime", None)
    monkeypatch.setitem(sys.modules, "tokenizers", None)
    embedder = OnnxMiniLmEmbedder(cache_dir=tmp_path)
    with pytest.raises(ImportError):
        embedder.embed_query("x")


def _fake_onnx(monkeypatch) -> None:
    import numpy as np

    class Encoding:
        ids = [1, 2, 3]
        attention_mask = [1, 1, 1]

    class Tokenizer:
        @classmethod
        def from_file(cls, _path: str):
            return cls()

        def enable_truncation(self, max_length: int) -> None:
            assert max_length > 0

        def enable_padding(self) -> None:
            return None

        def encode_batch(self, texts):
            return [Encoding() for _ in texts]

    class Session:
        def __init__(self, _path: str, providers=None) -> None:
            assert providers == ["CPUExecutionProvider"]

        def get_inputs(self):
            return [
                types.SimpleNamespace(name="input_ids"),
                types.SimpleNamespace(name="attention_mask"),
            ]

        def run(self, _names, feeds):
            batch, seq = feeds["input_ids"].shape
            return [np.ones((batch, seq, 4), dtype=np.float32)]

    ort = types.ModuleType("onnxruntime")
    ort.InferenceSession = Session
    tokenizers = types.ModuleType("tokenizers")
    tokenizers.Tokenizer = Tokenizer
    monkeypatch.setitem(sys.modules, "onnxruntime", ort)
    monkeypatch.setitem(sys.modules, "tokenizers", tokenizers)


def test_onnx_embedder_fake_model(tmp_path, monkeypatch) -> None:
    _fake_onnx(monkeypatch)
    (tmp_path / "model.onnx").write_bytes(b"model")
    (tmp_path / "tokenizer.json").write_text("{}", encoding="utf-8")

    embedder = OnnxMiniLmEmbedder(cache_dir=tmp_path)
    vectors = embedder.embed_documents(["a", "b"])
    assert len(vectors) == 2
    assert len(vectors[0]) == 4
    assert embedder.dimension == 4
    assert abs(sum(value * value for value in vectors[0]) - 1.0) < 1e-5
    assert len(embedder.embed_query("x")) == 4


def test_get_embedder_minilm_missing_raises(monkeypatch) -> None:
    monkeypatch.setitem(sys.modules, "sentence_transformers", None)
    with pytest.raises(ImportError):
        get_embedder("minilm")


def test_get_embedder_unknown() -> None:
    with pytest.raises(ValueError):
        get_embedder("nope")
```
