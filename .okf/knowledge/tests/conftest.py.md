---
type: Source
title: conftest.py
description: Source file tests/conftest.py (python).
resource: /tests/conftest.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /tests/conftest.py
  title: tests/conftest.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: e49ae5d4f266b7c4abcf13142fcafce5f50176e41236380e091dfe692ecdd0e9
okf_id: okf_6e986424f412b131ffcb2f5399cf0f09
---

# Overview

Auto-generated concept for `tests/conftest.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/conftest.py` |
| Bytes | 1665 |
| Lines | 65 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `bundle` | 46 |

## API Documentation

````text
[module] conftest

Shared fixtures for the okfoo test suite.

[function] bundle

A minimal conformant v0.3 bundle with a manifest.
````

## Content

Excerpt of `tests/conftest.py` (captured at generation).

```python
"""Shared fixtures for the okfoo test suite."""

from __future__ import annotations

from pathlib import Path

import pytest

MANIFEST = """\
okf_version: "0.3"
base:
  name: "Test base"
  roots:
    - path: "."
      exclude_patterns: []
  reserved_files:
    index: "index.md"
    log: "log.md"
  link_resolution:
    scope: base
    external_refs: []
profile:
  date_fields: [created, updated]
  types:
    Note:
      required: [type]
      optional: [title, description, tags, status, generated, verified, sources]
      status_values: [draft, stable, deprecated]
    Reference:
      required: [type]
      optional: [title, description, tags, status]
      status_values: [draft, stable, deprecated]
hygiene:
  broken_links: warn
  split_candidates: off
  reserved_files: off
  unknown_fields: warn
  okf_v02_shapes: warn
  legacy_forms: off
  stale_content: warn
  untyped_markdown: error
"""


@pytest.fixture()
def bundle(tmp_path: Path) -> Path:
    """A minimal conformant v0.3 bundle with a manifest."""
    root = tmp_path / "base"
    root.mkdir()
    (root / "okf-base.yaml").write_text(MANIFEST, encoding="utf-8")
    (root / "index.md").write_text(
        '---\nokf_version: "0.3"\ntitle: Test\n---\n\n# Notes\n\n'
        "* [One](one.md) - first note\n",
        encoding="utf-8",
    )
    (root / "one.md").write_text(
        "---\ntype: Note\ntitle: One\ndescription: A note.\nstatus: stable\n---\n\n"
        "# One\n\nBody about caching.\n",
        encoding="utf-8",
    )
    (root / "two.md").write_text(
        "---\ntype: Reference\ntitle: Two\n---\n\n# Two\n\nSee [One](one.md).\n",
        encoding="utf-8",
    )
    return root
```
