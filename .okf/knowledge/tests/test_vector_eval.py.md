---
type: Source
title: test_vector_eval.py
description: Source file tests/test_vector_eval.py (python).
resource: /tests/test_vector_eval.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T23:21:29+00:00'
sources:
- id: source
  resource: /tests/test_vector_eval.py
  title: tests/test_vector_eval.py
  last_modified: '2026-12-09T23:21:29+00:00'
x-okfoo-source-hash: bfc32a6357ce29ba4939212913db3403a26f9871c8aa3b99a192d91ec201d2ef
okf_id: okf_f7829c640153ea4d5fec2d07b38d5962
---

# Overview

Auto-generated concept for `tests/test_vector_eval.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_vector_eval.py` |
| Bytes | 6258 |
| Lines | 206 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `test_hashing_embedder_is_deterministic` | 24 |
| function | `test_get_embedder_hash` | 33 |
| function | `test_build_store_and_search` | 38 |
| function | `test_store_round_trip_and_status` | 49 |
| function | `test_store_rejects_incompatible_format` | 60 |
| function | `test_search_hits_maps_to_concepts` | 67 |
| class | `_CountingEmbedder` | 77 |
| method | `_CountingEmbedder.__init__` | 78 |
| method | `_CountingEmbedder.embed_documents` | 82 |
| function | `test_incremental_vector_reuses_unchanged_chunks` | 87 |
| function | `test_evaluate_lexical` | 106 |
| function | `test_evaluate_grouped` | 128 |
| function | `test_cli_eval_thresholds` | 154 |

## API Documentation

````text
[module] test_vector_eval

Tests for embeddings, the vector store and retrieval evaluation.
````

## Content

Excerpt of `tests/test_vector_eval.py` (captured at generation).

```python
"""Tests for embeddings, the vector store and retrieval evaluation."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from okfoo.embeddings import HashingEmbedder, get_embedder
from okfoo.eval import GoldenSet, evaluate, evaluate_grouped
from okfoo.parser import load_bundle
from okfoo.vector import (
    INDEX_FORMAT_VERSION,
    VectorIndexError,
    VectorStore,
    build_and_save,
    build_store,
    search_hits,
    status,
)


def test_hashing_embedder_is_deterministic() -> None:
    embedder = HashingEmbedder()
    first = embedder.embed_query("caching retry logic")
    second = embedder.embed_query("caching retry logic")
    assert first == second
    assert len(first) == embedder.dimension
    assert pytest.approx(sum(v * v for v in first)) == 1.0


def test_get_embedder_hash() -> None:
    embedder = get_embedder("hash")
    assert embedder.name.startswith("hash")


def test_build_store_and_search(bundle: Path) -> None:
    concepts = load_bundle(bundle)
    embedder = HashingEmbedder()
    store = build_store(concepts, embedder)
    assert store.size >= len(concepts)
    scored = store.search_text(embedder, "caching", top_k=5)
    assert scored
    assert scored[0][1] > 0
    assert "caching" in scored[0][0].text.lower()


def test_store_round_trip_and_status(bundle: Path, tmp_path: Path) -> None:
    concepts = load_bundle(bundle)
    store = build_and_save(concepts, HashingEmbedder(), tmp_path / "vector.json")
    loaded = VectorStore.load(tmp_path / "vector.json")
    assert loaded.size == store.size
    assert loaded.dimension == store.dimension
    info = status(tmp_path / "vector.json")
    assert info["chunks"] == store.size
    assert info["format_version"] == INDEX_FORMAT_VERSION


def test_store_rejects_incompatible_format(tmp_path: Path) -> None:
    path = tmp_path / "vector.json"
    path.write_text(json.dumps({"format_version": 999, "items": []}), encoding="utf-8")
    with pytest.raises(VectorIndexError):
        VectorStore.load(path)


def test_search_hits_maps_to_concepts(bundle: Path) -> None:
    concepts = load_bundle(bundle)
    embedder = HashingEmbedder()
    store = build_store(concepts, embedder)
    by_id = {c.concept_id: c for c in concepts if c.concept_id}
    hits = search_hits(store, embedder, "caching", by_id, top_k=5)
    assert hits
    assert hits[0].concept.concept_id == "one"


class _CountingEmbedder(HashingEmbedder):
    def __init__(self) -> None:
        super().__init__()
        self.documents = 0

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        self.documents += len(texts)
        return super().embed_documents(texts)


def test_incremental_vector_reuses_unchanged_chunks(bundle: Path) -> None:
    concepts = load_bundle(bundle)
    first_embedder = _CountingEmbedder()
    first = build_store(concepts, first_embedder)
    assert first_embedder.documents > 0

    replay_embedder = _CountingEmbedder()
    build_store(concepts, replay_embedder, previous=first)
    assert replay_embedder.documents == 0

    (bundle / "one.md").write_text(
        "---\ntype: Note\ntitle: One\n---\n\n# One\n\nCompletely new text.\n",
        encoding="utf-8",
    )
    changed_embedder = _CountingEmbedder()
    build_store(load_bundle(bundle), changed_embedder, previous=first)
    assert 0 < changed_embedder.documents < first_embedder.documents


def test_evaluate_lexical(bundle: Path, tmp_path: Path) -> None:
    golden_path = tmp_path / "golden.json"
    golden_path.write_text(
        json.dumps(
            {
                "k": 5,
                "cases": [
                    {"query": "caching", "expected_docs": ["one.md"]},
                    {"query": "two", "expected_docs": ["two.md"]},
                ],
            }
        ),
        encoding="utf-8",
    )
    golden = GoldenSet.load(golden_path)
    assert len(golden.cases) == 2
    concepts = load_bundle(bundle)
    reports = evaluate(concepts, golden, strategies=("lexical",))
    assert reports[0].aggregate.recall == 1.0
    assert reports[0].aggregate.mrr == 1.0


def test_evaluate_grouped(bundle: Path, tmp_path: Path) -> None:
    golden_path = tmp_path / "golden.json"
    golden_path.write_text(
        json.dumps(
            {
                "k": 5,
                "cases": [
                    {"query": "caching", "expected_docs": ["one.md"]},
                    {"query": "two", "expected_docs": ["two.md"]},
                ],
            }
        ),
        encoding="utf-8",
    )
    golden = GoldenSet.load(golden_path)
    concepts = load_bundle(bundle)
    reports = evaluate_grouped(
        concepts, golden, group_by="source", strategies=("lexical",)
    )
    assert reports[0].aggregate.relevant_source_recall == 1.0
    assert 0.0 <= reports[0].aggregate.group_ndcg <= 1.0
    assert 0.0 < reports[0].aggregate.diversity <= 1.0
    assert 0.0 < reports[0].aggregate.same_source_occupancy <= 1.0
    assert reports[0].cases[0].groups >= 1


def test_cli_eval_thresholds(bundle: Path, tmp_path: Path, capsys) -> None:
    from okfoo.cli import build_parser

    golden_path = tmp_path / "golden.json"
    golden_path.write_text(
        json.dumps(
            {"k": 5, "cases": [{"query": "caching", "expected_docs": ["one.md"]}]}
        ),
        encoding="utf-8",
    )
    parser = build_parser()

    args = parser.parse_args(
        [
            "eval",
            "--bundle",
            str(bundle),
            "--golden",
            str(golden_path),
            "--min-recall",
            "1.0",
        ]
    )
    assert args.func(args) == 0

    args = parser.parse_args(
        [
            "eval",
            "--bundle",
            str(bundle),
            "--golden",
            str(golden_path),
            "--min-recall",
            "2.0",
        ]
    )
    assert args.func(args) == 1

    args = parser.parse_args(
        [
            "eval",
            "--bundle",
            str(bundle),
            "--golden",
            str(golden_path),
            "--group-by",
            "source",
            "--min-src-recall",
            "1.0",
        ]
    )
    assert args.func(args) == 0
    assert "SrcRecall" in capsys.readouterr().out
```
