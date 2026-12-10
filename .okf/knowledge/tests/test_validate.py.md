---
type: Source
title: test_validate.py
description: Source file tests/test_validate.py (python).
resource: /tests/test_validate.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T13:43:56+00:00'
sources:
- id: source
  resource: /tests/test_validate.py
  title: tests/test_validate.py
  last_modified: '2026-12-10T13:43:56+00:00'
x-okfoo-source-hash: d54dd9140dc2b016273e1a697077c8e76ad99226932d3fb3b7440d233306f45a
okf_id: okf_7505b6464d1a3b69b493fb2b2f00be90
---

# Overview

Auto-generated concept for `tests/test_validate.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_validate.py` |
| Bytes | 2051 |
| Lines | 55 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `test_conformant_bundle_passes` | 10 |
| function | `test_missing_type_fails` | 16 |
| function | `test_invalid_frontmatter_fails` | 23 |
| function | `test_status_vocabulary_violation_is_profile_error` | 30 |
| function | `test_diagnostic_paths_use_posix` | 41 |
| function | `test_dot_paths_skipped_on_v03` | 49 |

## API Documentation

````text
[module] test_validate

Integration tests for the vendored OKF v0.3 validator.
````

## Content

Excerpt of `tests/test_validate.py` (captured at generation).

```python
"""Integration tests for the vendored OKF v0.3 validator."""

from __future__ import annotations

from pathlib import Path

from okfoo.validate import run_validate


def test_conformant_bundle_passes(bundle: Path) -> None:
    errors, code = run_validate(bundle / "okf-base.yaml", [bundle])
    assert code == 0
    assert not [e for e in errors if e.severity == "error"]


def test_missing_type_fails(bundle: Path) -> None:
    (bundle / "bad.md").write_text("---\ntitle: Bad\n---\n\nbody\n", encoding="utf-8")
    errors, code = run_validate(bundle / "okf-base.yaml", [bundle])
    assert code == 1
    assert any(e.code == "F002" for e in errors)


def test_invalid_frontmatter_fails(bundle: Path) -> None:
    (bundle / "bad.md").write_text("---\ntype: [\n---\n\nbody\n", encoding="utf-8")
    errors, code = run_validate(bundle / "okf-base.yaml", [bundle])
    assert code == 1
    assert any(e.code == "F001" for e in errors)


def test_status_vocabulary_violation_is_profile_error(bundle: Path) -> None:
    (bundle / "one.md").write_text(
        "---\ntype: Note\nstatus: wip\n---\n\nbody\n", encoding="utf-8"
    )
    errors, code = run_validate(bundle / "okf-base.yaml", [bundle])
    # The manifest declares status_values, so a value outside the vocabulary is
    # a profile violation (not an OKF core violation).
    assert code == 1
    assert any(e.tier == "profile" for e in errors)


def test_diagnostic_paths_use_posix(bundle: Path) -> None:
    nested = bundle / "nested"
    nested.mkdir()
    (nested / "bad.md").write_text("---\ntitle: Bad\n---\n\nbody\n", encoding="utf-8")
    errors, _ = run_validate(bundle / "okf-base.yaml", [bundle])
    assert any(error.file == "nested/bad.md" for error in errors)


def test_dot_paths_skipped_on_v03(bundle: Path) -> None:
    dot = bundle / ".drafts"
    dot.mkdir()
    (dot / "draft.md").write_text("no frontmatter\n", encoding="utf-8")
    errors, code = run_validate(bundle / "okf-base.yaml", [bundle])
    assert code == 0
    assert all(".drafts" not in e.file for e in errors)
```
