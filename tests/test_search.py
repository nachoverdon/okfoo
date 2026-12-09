"""Tests for lexical search, fusion helpers and grouping."""

from __future__ import annotations

from pathlib import Path

from okfoo.parser import load_bundle
from okfoo.search import BM25Index, group_hits, search, tokenize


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
