---
type: Source
title: test_tool.py
description: Source file tests/test_tool.py (python).
resource: /tests/test_tool.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /tests/test_tool.py
  title: tests/test_tool.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: eed8956eb49877cc23da7a37e3a4e21d39aab019814533094996a2ec05339418
okf_id: okf_e7be2139758c292a66e95fa34941dd4a
---

# Overview

Auto-generated concept for `tests/test_tool.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_tool.py` |
| Bytes | 3860 |
| Lines | 117 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_write` | 18 |
| function | `test_manifest_filters_modes_and_budget` | 23 |
| function | `test_manifest_for_path_matches_glob` | 52 |
| function | `test_governance_and_code_refs_validation` | 63 |
| function | `test_context_reads_by_id` | 75 |
| function | `test_memory_check_finds_duplicates` | 90 |
| function | `test_stale_refs` | 106 |

## API Documentation

````text
[module] test_tool

Tests for the agent-facing tool surface.
````

## Content

Excerpt of `tests/test_tool.py` (captured at generation).

```python
"""Tests for the agent-facing tool surface."""

from __future__ import annotations

from pathlib import Path

from okfoo.parser import load_bundle, parse_concept
from okfoo.tool import (
    code_refs_of,
    context,
    governance_of,
    manifest,
    memory_check,
    stale_refs,
)


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_manifest_filters_modes_and_budget(tmp_path: Path) -> None:
    _write(
        tmp_path / "a.md",
        "---\ntype: Note\ntitle: A\ntags: [go]\ngovernance: constraint\n"
        "code_refs: ['src/**/*.py']\ndescription: first\n---\n\nbody\n",
    )
    _write(
        tmp_path / "b.md", "---\ntype: Reference\ntitle: B\ntags: [docs]\n---\n\nbody\n"
    )
    concepts = load_bundle(tmp_path)

    all_items = manifest(concepts)
    assert all_items["total"] == 2

    notes = manifest(concepts, types=("Note",))
    assert notes["total"] == 1

    tagged = manifest(concepts, tags=("go",))
    assert tagged["total"] == 1

    summary = manifest(concepts, mode="summary")
    assert "status" not in summary["items"][0]
    assert "description" in summary["items"][0]

    budget = manifest(concepts, max_tokens=1)
    assert budget["truncated"] is True
    assert budget["omitted_count"] >= 1


def test_manifest_for_path_matches_glob(tmp_path: Path) -> None:
    _write(
        tmp_path / "a.md",
        "---\ntype: Note\ntitle: A\ncode_refs: ['src/**/*.py']\n---\n\nbody\n",
    )
    concepts = load_bundle(tmp_path)
    assert manifest(concepts, for_path="src/pkg/app.py")["total"] == 1
    assert manifest(concepts, for_path="src/app.py")["total"] == 1
    assert manifest(concepts, for_path="docs/readme.md")["total"] == 0


def test_governance_and_code_refs_validation(tmp_path: Path) -> None:
    _write(
        tmp_path / "a.md",
        "---\ntype: Note\ngovernance: hold\n"
        "code_refs: ['src/a.py', '/etc/passwd', '../escape', 'src\\\\win.py']\n---\n\nbody\n",
    )
    concept = parse_concept(tmp_path / "a.md", root=tmp_path)
    assert concept is not None
    assert governance_of(concept) == "hold"
    assert code_refs_of(concept) == ("src/a.py",)


def test_context_reads_by_id(tmp_path: Path) -> None:
    _write(
        tmp_path / "a.md",
        "---\ntype: Note\ntitle: A\nokf_id: okf_11111111111111111111111111111111\n"
        "---\n\n# Body\n",
    )
    concepts = load_bundle(tmp_path)
    items = context(concepts, ("okf://concept/okf_11111111111111111111111111111111",))
    assert not items
    items = context(concepts, ("okf_11111111111111111111111111111111",))
    assert items and items[0]["title"] == "A"
    items = context(concepts, ("a",))
    assert items and items[0]["path"] == "a"


def test_memory_check_finds_duplicates(tmp_path: Path) -> None:
    _write(
        tmp_path / "note.md",
        "---\ntype: Note\ntitle: Redis cache\n---\n\n"
        "Redis cache invalidation strategy for sessions.\n",
    )
    _write(
        tmp_path / "other.md",
        "---\ntype: Note\ntitle: Unrelated\n---\n\nSomething completely different.\n",
    )
    concepts = load_bundle(tmp_path)
    result = memory_check(concepts, "redis cache invalidation")
    assert result["verdict"] == "possible_duplicate"
    assert result["candidates"][0]["path"] == "note"


def test_stale_refs(tmp_path: Path) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "keep.py").write_text("x = 1\n", encoding="utf-8")
    bundle = tmp_path / "bundle"
    _write(
        bundle / "a.md",
        "---\ntype: Note\ncode_refs: ['src/keep.py', 'src/missing.py']\n---\n\nbody\n",
    )
    concepts = load_bundle(bundle)
    result = stale_refs(concepts, tmp_path)
    assert result["complete"] is True
    assert {entry["ref"] for entry in result["stale"]} == {"src/missing.py"}
```
