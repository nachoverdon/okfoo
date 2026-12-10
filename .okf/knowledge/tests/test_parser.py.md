---
type: Source
title: test_parser.py
description: Source file tests/test_parser.py (python).
resource: /tests/test_parser.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /tests/test_parser.py
  title: tests/test_parser.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: cf4e4559ed8cd5936a994f3f5c650720eb005d51f578a47d568cb0ca60619dbf
okf_id: okf_6c2abe64e07a1e0a88b1e81469630c2b
---

# Overview

Auto-generated concept for `tests/test_parser.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_parser.py` |
| Bytes | 2288 |
| Lines | 75 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `test_parse_concept_keeps_extension_keys` | 16 |
| function | `test_reserved_files_are_not_concepts` | 26 |
| function | `test_file_without_type_is_not_a_concept` | 32 |
| function | `test_dot_paths_are_skipped` | 38 |
| function | `test_load_bundle` | 46 |
| function | `test_round_trip_preserves_unknown_keys` | 51 |
| function | `test_new_concept_required_type_only` | 71 |

## API Documentation

````text
[module] test_parser

Tests for parsing and serializing concepts.
````

## Content

Excerpt of `tests/test_parser.py` (captured at generation).

```python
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
```
