---
type: Source
title: test_capture.py
description: Source file tests/test_capture.py (python).
resource: /tests/test_capture.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T13:28:27+00:00'
sources:
- id: source
  resource: /tests/test_capture.py
  title: tests/test_capture.py
  last_modified: '2026-12-10T13:28:27+00:00'
x-okfoo-source-hash: 6f8e23a7aa924e3cc4e717e31f71a90e2dfcffb61603df61ef067e0b79d5acc8
okf_id: okf_79b8a6252e791d71ddb2a6e4b0eb6111
---

# Overview

Auto-generated concept for `tests/test_capture.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_capture.py` |
| Bytes | 2979 |
| Lines | 93 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `test_capture_note_and_idempotency` | 19 |
| function | `test_capture_feedback` | 46 |
| function | `test_capture_validation` | 58 |
| function | `test_append_log_creates_and_appends` | 69 |
| function | `test_append_log_idempotent` | 82 |
| function | `test_slugify` | 89 |

## API Documentation

````text
[module] test_capture

Tests for durable capture (notes, feedback, log).
````

## Content

Excerpt of `tests/test_capture.py` (captured at generation).

```python
"""Tests for durable capture (notes, feedback, log)."""

from __future__ import annotations

from pathlib import Path

import pytest

from okfoo.capture import (
    CaptureError,
    append_log,
    capture_feedback,
    capture_note,
    slugify,
)
from okfoo.parser import parse_concept


def test_capture_note_and_idempotency(tmp_path: Path) -> None:
    result = capture_note(
        tmp_path,
        title="Retry policy",
        body="Use exponential backoff.",
        idempotency_key="note-1",
        tags=["retry", "ops"],
    )
    assert result.created is True
    assert result.path.exists()
    concept = parse_concept(result.path, root=tmp_path)
    assert concept is not None
    assert concept.type == "Note"
    assert concept.frontmatter["memory_state"] == "proposed"
    assert concept.frontmatter["x-okfoo-idempotency-key"] == "note-1"
    assert "retry" in concept.tags

    replay = capture_note(
        tmp_path,
        title="Retry policy",
        body="Use exponential backoff.",
        idempotency_key="note-1",
    )
    assert replay.created is False
    assert replay.path == result.path


def test_capture_feedback(tmp_path: Path) -> None:
    result = capture_feedback(
        tmp_path,
        title="Search quality",
        body="Results are relevant.",
        idempotency_key="fb-1",
    )
    concept = parse_concept(result.path, root=tmp_path)
    assert concept is not None
    assert concept.type == "Feedback"


def test_capture_validation(tmp_path: Path) -> None:
    with pytest.raises(CaptureError):
        capture_note(tmp_path, title="x", body="y", idempotency_key="bad key")
    with pytest.raises(CaptureError):
        capture_note(tmp_path, title="", body="y", idempotency_key="k")
    with pytest.raises(CaptureError):
        capture_note(tmp_path, title="x", body="   ", idempotency_key="k")
    with pytest.raises(CaptureError):
        capture_note(tmp_path, title="x", body="y" * 70_000, idempotency_key="k")


def test_append_log_creates_and_appends(tmp_path: Path) -> None:
    first = append_log(tmp_path, entry="Initialized the bundle.")
    assert first.created is True
    content = first.path.read_text(encoding="utf-8")
    assert "# Directory Update Log" in content
    assert "Initialized the bundle." in content

    append_log(tmp_path, entry="Added a note.")
    content = first.path.read_text(encoding="utf-8")
    assert content.count("## ") == 1  # same-day section reused
    assert "Added a note." in content


def test_append_log_idempotent(tmp_path: Path) -> None:
    first = append_log(tmp_path, entry="One.", idempotency_key="log-1")
    second = append_log(tmp_path, entry="One.", idempotency_key="log-1")
    assert second.created is False
    assert second.path == first.path


def test_slugify() -> None:
    assert slugify("Hello, World!") == "hello-world"
    assert slugify("...") == "capture"
    assert len(slugify("a" * 100)) <= 64
    assert slugify("0" * 63 + ":0") == "0" * 63
```
