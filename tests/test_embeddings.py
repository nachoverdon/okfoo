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
