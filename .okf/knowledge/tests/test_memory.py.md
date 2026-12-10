---
type: Source
title: test_memory.py
description: Source file tests/test_memory.py (python).
resource: /tests/test_memory.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /tests/test_memory.py
  title: tests/test_memory.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: bb9e2dcda1b6f974b1db8e171629be54227bab15b3f2684823bf6751bd476b2b
okf_id: okf_6c724b4359ac6a6f4c6768f2eca8d155
---

# Overview

Auto-generated concept for `tests/test_memory.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_memory.py` |
| Bytes | 4185 |
| Lines | 126 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_write_note` | 19 |
| function | `test_decline_undo_approve` | 46 |
| function | `test_invalid_transitions` | 66 |
| function | `test_views_current_all_history` | 77 |
| function | `test_updates_relation_supersedes_target` | 97 |
| function | `test_review_queue_orders_by_confidence` | 111 |
| function | `test_build_view_defaults` | 118 |

## API Documentation

````text
[module] test_memory

Tests for temporal memory views and review transitions.
````

## Content

Excerpt of `tests/test_memory.py` (captured at generation).

```python
"""Tests for temporal memory views and review transitions."""

from __future__ import annotations

from pathlib import Path

import pytest

from okfoo.memory import (
    MemoryError_,
    build_view,
    review,
    review_queue,
    view_memories,
)
from okfoo.parser import load_bundle, parse_concept


def _write_note(
    path: Path,
    *,
    state: str = "proposed",
    confidence: float = 0.7,
    relation: dict | None = None,
    okf_id: str | None = None,
    body: str = "Body.",
) -> None:
    lines = [
        "---",
        "type: Note",
        f"title: {path.stem}",
        f"memory_state: {state}",
        f"memory_confidence: {confidence}",
    ]
    if okf_id:
        lines.append(f"okf_id: {okf_id}")
    if relation:
        lines.append("memory_relation:")
        lines.append(f"  kind: {relation['kind']}")
        lines.append("  targets: [" + ", ".join(relation["targets"]) + "]")
    lines.extend(["---", "", body, ""])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def test_decline_undo_approve(tmp_path: Path) -> None:
    path = tmp_path / "note.md"
    _write_note(path)

    declined = review(
        path, action="decline", expected_state="proposed", bundle=tmp_path
    )
    assert declined.frontmatter["memory_state"] == "declined"
    assert declined.frontmatter["x-okfoo-original-confidence"] == 0.7

    undone = review(path, action="undo", expected_state="declined", bundle=tmp_path)
    assert undone.frontmatter["memory_state"] == "proposed"
    assert undone.frontmatter["memory_confidence"] == 0.7

    approved = review(
        path, action="approve", expected_state="proposed", bundle=tmp_path
    )
    assert approved.frontmatter["memory_state"] == "active"


def test_invalid_transitions(tmp_path: Path) -> None:
    path = tmp_path / "note.md"
    _write_note(path, state="active")
    with pytest.raises(MemoryError_):
        review(path, action="decline", bundle=tmp_path)
    # undo is allowed from active (un-approve) but not from proposed.
    review(path, action="undo", bundle=tmp_path)
    with pytest.raises(MemoryError_):
        review(path, action="undo", bundle=tmp_path)


def test_views_current_all_history(tmp_path: Path) -> None:
    _write_note(tmp_path / "active.md", state="active", confidence=0.9)
    _write_note(tmp_path / "proposed.md", state="proposed", confidence=0.4)
    _write_note(tmp_path / "declined.md", state="declined", confidence=0.2)
    concepts = load_bundle(tmp_path)

    current = {v.concept.path.name for v in view_memories(concepts, view="current")}
    assert current == {"active.md"}

    everything = view_memories(concepts, view="all")
    assert {v.concept.path.name for v in everything} == {
        "active.md",
        "proposed.md",
        "declined.md",
    }

    history = {v.concept.path.name for v in view_memories(concepts, view="history")}
    assert history == {"declined.md"}


def test_updates_relation_supersedes_target(tmp_path: Path) -> None:
    target_id = "okf_11111111111111111111111111111111"
    _write_note(tmp_path / "old.md", state="active", okf_id=target_id, confidence=0.5)
    _write_note(
        tmp_path / "new.md",
        state="active",
        okf_id="okf_22222222222222222222222222222222",
        confidence=0.8,
        relation={"kind": "updates", "targets": [target_id]},
    )
    current = {v.concept.path.name for v in view_memories(load_bundle(tmp_path))}
    assert current == {"new.md"}


def test_review_queue_orders_by_confidence(tmp_path: Path) -> None:
    _write_note(tmp_path / "low.md", confidence=0.2)
    _write_note(tmp_path / "high.md", confidence=0.9)
    queue = review_queue(load_bundle(tmp_path))
    assert [item.concept.path.name for item in queue] == ["high.md", "low.md"]


def test_build_view_defaults(tmp_path: Path) -> None:
    path = tmp_path / "plain.md"
    path.write_text("---\ntype: Note\n---\n\nBody.\n", encoding="utf-8")
    concept = parse_concept(path, root=tmp_path)
    assert concept is not None
    view = build_view(concept)
    assert view.state == "active"
    assert view.confidence is None
    assert view.current is True
```
