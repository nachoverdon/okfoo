---
type: Source
title: test_watch.py
description: Source file tests/test_watch.py (python).
resource: /tests/test_watch.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /tests/test_watch.py
  title: tests/test_watch.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: 5524c8878ca7db730623d1fece56711e2f06f60bf384848b35e35d7178290393
okf_id: okf_8e2e597b2899b4fccfb3dfdcac51886c
---

# Overview

Auto-generated concept for `tests/test_watch.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_watch.py` |
| Bytes | 1013 |
| Lines | 36 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `test_fingerprint_changes_with_content` | 11 |
| function | `test_watch_once_generates_bundle` | 25 |

## API Documentation

````text
[module] test_watch

Tests for the polling watcher.
````

## Content

Excerpt of `tests/test_watch.py` (captured at generation).

```python
"""Tests for the polling watcher."""

from __future__ import annotations

import os
from pathlib import Path

from okfoo.watch import fingerprint, watch


def test_fingerprint_changes_with_content(tmp_path: Path) -> None:
    (tmp_path / "a.py").write_text("x = 1\n", encoding="utf-8")
    first = fingerprint(tmp_path)
    assert fingerprint(tmp_path) == first

    path = tmp_path / "a.py"
    path.write_text("x = 2\n", encoding="utf-8")
    os.utime(path, (1, 1))
    assert fingerprint(tmp_path) != first

    (tmp_path / "b.py").write_text("y = 3\n", encoding="utf-8")
    assert fingerprint(tmp_path) != first


def test_watch_once_generates_bundle(tmp_path: Path) -> None:
    (tmp_path / "app.py").write_text("def run():\n    pass\n", encoding="utf-8")
    reports = []
    watch(
        tmp_path,
        output=Path(".okf/knowledge"),
        once=True,
        quiet=True,
        on_change=reports.append,
    )
    assert reports
    assert (tmp_path / ".okf" / "knowledge" / "app.py.md").exists()
```
