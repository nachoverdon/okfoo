---
type: Source
title: test_search.py
description: Source file tests/test_search.py (python).
resource: /tests/test_search.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T10:21:25+00:00'
sources:
- id: source
  resource: /tests/test_search.py
  title: tests/test_search.py
  last_modified: '2026-12-10T10:21:25+00:00'
x-okfoo-source-hash: 29b60a26813013c44e8bd844793761addc8898db23e8f934cdc577713daaf9fa
okf_id: okf_6482ebbf4f51be31931c70c497c58ec4
---

# Overview

Auto-generated concept for `tests/test_search.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_search.py` |
| Bytes | 5822 |
| Lines | 184 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_fake_sentence_transformers` | 23 |
| function | `test_tokenize_splits_identifiers` | 49 |
| function | `test_tokenize_cjk_bigrams` | 58 |
| function | `test_tokenize_removes_stopwords` | 63 |
| function | `test_bm25_ranks_relevant_concept` | 68 |
| function | `test_search_returns_no_zero_score` | 77 |
| function | `test_group_hits_by_folder` | 83 |
| function | `test_semantic_index_ranks_by_similarity` | 96 |
| function | `test_hybrid_search_fuses_channels` | 106 |
| function | `test_semantic_search_unavailable` | 115 |
| function | `test_fuse_hits_dedupes_and_labels_both` | 125 |
| function | `test_semantic_search_with_provided_embedder` | 143 |
| function | `test_bm25_cache_round_trip` | 152 |
| function | `test_bm25_cache_hits_and_invalidates` | 163 |

## API Documentation

````text
[module] test_search

Tests for lexical search, fusion helpers and grouping.
````

## Content

Excerpt of `tests/test_search.py` (captured at generation).

```python
"""Tests for lexical search, fusion helpers and grouping."""

from __future__ import annotations

import sys
import types
from pathlib import Path

from okfoo.embeddings import HashingEmbedder
from okfoo.parser import load_bundle
from okfoo.search import (
    BM25Index,
    SearchHit,
    SemanticIndex,
    fuse_hits,
    group_hits,
    search,
    tokenize,
)
from okfoo.spec import concept_from_frontmatter


def _fake_sentence_transformers(monkeypatch) -> None:
    class Model:
        def __init__(self, _name: str) -> None:
            pass

        def get_sentence_embedding_dimension(self) -> int:
            return 3

        def encode(self, texts, normalize_embeddings: bool = True):
            def vector(text: str) -> list[float]:
                lowered = text.lower()
                if "caching" in lowered:
                    return [1.0, 0.0, 0.0]
                if "retry" in lowered:
                    return [0.0, 1.0, 0.0]
                return [0.0, 0.0, 1.0]

            if isinstance(texts, str):
                return vector(texts)
            return [vector(text) for text in texts]

    module = types.ModuleType("sentence_transformers")
    module.SentenceTransformer = Model
    monkeypatch.setitem(sys.modules, "sentence_transformers", module)


def test_tokenize_splits_identifiers() -> None:
    tokens = tokenize("okf_semantic_search camelCaseValue")
    assert "okf" in tokens
    assert "semantic" in tokens
    assert "search" in tokens
    assert "camel" in tokens
    assert "case" in tokens


def test_tokenize_cjk_bigrams() -> None:
    tokens = tokenize("知识库")
    assert tokens == ["知识", "识库"]


def test_tokenize_removes_stopwords() -> None:
    tokens = tokenize("how do I validate a bundle")
    assert tokens == ["validate", "bundle"]


def test_bm25_ranks_relevant_concept(bundle: Path) -> None:
    concepts = load_bundle(bundle)
    index = BM25Index.build(concepts)
    hits = index.search("caching")
    assert hits
    assert hits[0].title == "One"
    assert hits[0].score > 0


def test_search_returns_no_zero_score(bundle: Path) -> None:
    concepts = load_bundle(bundle)
    hits = search(concepts, "nonexistentterm")
    assert hits == []


def test_group_hits_by_folder(bundle: Path) -> None:
    (bundle / "sub").mkdir()
    (bundle / "sub" / "three.md").write_text(
        "---\ntype: Note\ntitle: Three\n---\n\n# Three\n\ncaching again\n",
        encoding="utf-8",
    )
    concepts = load_bundle(bundle)
    hits = search(concepts, "caching", top_k=10)
    groups = group_hits(hits, group_by="folder")
    assert "sub" in groups
    assert "." in groups


def test_semantic_index_ranks_by_similarity(bundle: Path, monkeypatch) -> None:
    _fake_sentence_transformers(monkeypatch)
    concepts = load_bundle(bundle)
    index = SemanticIndex.build(concepts)
    hits = index.search("caching", top_k=5)
    assert hits
    assert hits[0].title == "One"
    assert hits[0].channel == "semantic"


def test_hybrid_search_fuses_channels(bundle: Path, monkeypatch) -> None:
    _fake_sentence_transformers(monkeypatch)
    concepts = load_bundle(bundle)
    hits = search(concepts, "caching", top_k=5, semantic=True)
    assert hits
    assert hits[0].title == "One"
    assert hits[0].channel == "both"


def test_semantic_search_unavailable(monkeypatch, bundle: Path) -> None:
    import pytest

    from okfoo.search import SemanticUnavailable

    monkeypatch.setitem(sys.modules, "sentence_transformers", None)
    with pytest.raises(SemanticUnavailable):
        search(load_bundle(bundle), "caching", semantic=True)


def test_fuse_hits_dedupes_and_labels_both() -> None:
    first = concept_from_frontmatter({"type": "Note", "title": "A"})
    second = concept_from_frontmatter({"type": "Note", "title": "B"})
    assert first is not None and second is not None
    lexical = [
        SearchHit(concept=first, score=1.0, channel="lexical", title="A"),
        SearchHit(concept=second, score=0.5, channel="lexical", title="B"),
    ]
    semantic = [
        SearchHit(concept=first, score=0.9, channel="semantic", title="A"),
    ]
    fused = fuse_hits(lexical, semantic, top_k=5)
    assert len(fused) == 2
    assert fused[0].title == "A"
    assert fused[0].channel == "both"
    assert fused[1].channel == "lexical"


def test_semantic_search_with_provided_embedder(bundle: Path) -> None:
    concepts = load_bundle(bundle)
    hits = search(
        concepts, "caching", semantic=True, semantic_embedder=HashingEmbedder()
    )
    assert hits
    assert any(hit.channel in {"semantic", "both"} for hit in hits)


def test_bm25_cache_round_trip(bundle: Path, tmp_path: Path) -> None:
    concepts = load_bundle(bundle)
    cache = tmp_path / "bm25.json"
    first = BM25Index.load_or_build(concepts, cache)
    second = BM25Index.load_or_build(concepts, cache)
    assert first.size == second.size
    assert [hit.path for hit in first.search("caching", top_k=3)] == [
        hit.path for hit in second.search("caching", top_k=3)
    ]


def test_bm25_cache_hits_and_invalidates(
    bundle: Path, tmp_path: Path, monkeypatch
) -> None:
    concepts = load_bundle(bundle)
    cache = tmp_path / "bm25.json"
    calls = {"count": 0}
    original = BM25Index.build.__func__

    def counting(cls, concepts_arg, *, max_chars=1024):
        calls["count"] += 1
        return original(cls, concepts_arg, max_chars=max_chars)

    monkeypatch.setattr(BM25Index, "build", classmethod(counting))
    BM25Index.load_or_build(concepts, cache)
    BM25Index.load_or_build(concepts, cache)
    assert calls["count"] == 1

    (bundle / "one.md").write_text(
        "---\ntype: Note\ntitle: One\n---\n\nnew body\n", encoding="utf-8"
    )
    BM25Index.load_or_build(load_bundle(bundle), cache)
    assert calls["count"] == 2
```
