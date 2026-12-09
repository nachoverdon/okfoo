"""Tests for parsing and serializing concepts."""

from __future__ import annotations

from pathlib import Path

from okfoo.parser import (
    iter_concept_files,
    load_bundle,
    new_concept,
    parse_concept,
    serialize_concept,
)


def test_parse_concept_keeps_extension_keys(bundle: Path) -> None:
    path = bundle / "one.md"
    concept = parse_concept(path, root=bundle)
    assert concept is not None
    assert concept.type == "Note"
    assert concept.title == "One"
    assert concept.concept_id == "one"
    assert concept.frontmatter["type"] == "Note"


def test_reserved_files_are_not_concepts(bundle: Path) -> None:
    assert parse_concept(bundle / "index.md", root=bundle) is None
    (bundle / "log.md").write_text("# Log\n", encoding="utf-8")
    assert parse_concept(bundle / "log.md", root=bundle) is None


def test_file_without_type_is_not_a_concept(bundle: Path) -> None:
    path = bundle / "readme.md"
    path.write_text("---\ntitle: No type\n---\n\nbody\n", encoding="utf-8")
    assert parse_concept(path, root=bundle) is None


def test_dot_paths_are_skipped(bundle: Path) -> None:
    dot = bundle / ".hidden"
    dot.mkdir()
    (dot / "secret.md").write_text("---\ntype: Note\n---\n\nx\n", encoding="utf-8")
    paths = iter_concept_files(bundle)
    assert all(".hidden" not in p.parts for p in paths)


def test_load_bundle(bundle: Path) -> None:
    concepts = load_bundle(bundle)
    assert {c.title for c in concepts} == {"One", "Two"}


def test_round_trip_preserves_unknown_keys(bundle: Path) -> None:
    path = bundle / "custom.md"
    original = (
        "---\n"
        "type: Note\n"
        "title: Custom\n"
        "x-acme-owner: alice\n"
        "tags: [a, b]\n"
        "---\n\n"
        "# Body\n\nText.\n"
    )
    path.write_text(original, encoding="utf-8")
    concept = parse_concept(path, root=bundle)
    assert concept is not None
    rendered = serialize_concept(concept)
    assert "x-acme-owner: alice" in rendered
    assert "type: Note" in rendered
    assert "# Body" in rendered


def test_new_concept_required_type_only() -> None:
    concept = new_concept(concept_type="Note")
    assert concept.type == "Note"
    rendered = serialize_concept(concept)
    assert rendered.startswith("---\ntype: Note\n---\n")
