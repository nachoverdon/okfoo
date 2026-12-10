---
type: Source
title: test_generate_binary.py
description: Source file tests/test_generate_binary.py (python).
resource: /tests/test_generate_binary.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T14:50:57+00:00'
sources:
- id: source
  resource: /tests/test_generate_binary.py
  title: tests/test_generate_binary.py
  last_modified: '2026-12-10T14:50:57+00:00'
x-okfoo-source-hash: 7a413d31ccd7303f94635945d05ba09a0d72f3710a50e0c691ce1f2cbf650ab4
---

# Overview

Auto-generated concept for `tests/test_generate_binary.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_generate_binary.py` |
| Bytes | 1014 |
| Lines | 27 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `test_scan_files_skips_binary_with_nul_bytes` | 10 |
| function | `test_generate_does_not_write_binary_concepts` | 20 |

## API Documentation

````text
[module] test_generate_binary

Tests for content-sniffed binary files.
````

## Content

Excerpt of `tests/test_generate_binary.py` (captured at generation).

```python
"""Tests for content-sniffed binary files."""

from __future__ import annotations

from pathlib import Path

from okfoo.generate import generate, scan_files


def test_scan_files_skips_binary_with_nul_bytes(tmp_path: Path) -> None:
    (tmp_path / "keep.py").write_text("x = 1\n", encoding="utf-8")
    binary = tmp_path / "capture.dat"
    binary.write_bytes(b"header\x00\x01\x02payload")

    sources, skipped = scan_files(tmp_path)
    assert {source.relative.as_posix() for source in sources} == {"keep.py"}
    assert binary in skipped


def test_generate_does_not_write_binary_concepts(tmp_path: Path) -> None:
    (tmp_path / "keep.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "bad.log").write_bytes(b"line\x00binary")

    report = generate(tmp_path, output=Path(".okf/knowledge"))
    assert (tmp_path / ".okf" / "knowledge" / "keep.py.md").exists()
    assert not (tmp_path / ".okf" / "knowledge" / "bad.log.md").exists()
    assert any(path.name == "bad.log" for path in report.skipped)
```
