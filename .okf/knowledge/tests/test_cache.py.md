---
type: Source
title: test_cache.py
description: Source file tests/test_cache.py (python).
resource: /tests/test_cache.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T23:36:08+00:00'
sources:
- id: source
  resource: /tests/test_cache.py
  title: tests/test_cache.py
  last_modified: '2026-12-09T23:36:08+00:00'
x-okfoo-source-hash: 60f9acde1eebe26f5709b54cdd7a1bb33add1389fc25505cc0b5b3e8c9ae46a5
---

# Overview

Auto-generated concept for `tests/test_cache.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_cache.py` |
| Bytes | 2189 |
| Lines | 62 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `test_validation_cache_hits_and_invalidates` | 12 |
| function | `test_validation_cache_bypass` | 41 |
| function | `test_cache_key_changes_with_manifest` | 56 |

## API Documentation

````text
[module] test_cache

Tests for the validation result cache.
````

## Content

Excerpt of `tests/test_cache.py` (captured at generation).

```python
"""Tests for the validation result cache."""

from __future__ import annotations

import os
from pathlib import Path

from okfoo.cache import cache_key, run_validate_cached
from okfoo.validate import run_validate


def test_validation_cache_hits_and_invalidates(
    bundle: Path, tmp_path: Path, monkeypatch
) -> None:
    manifest = bundle / "okf-base.yaml"
    cache_path = tmp_path / "cache.json"
    calls = {"count": 0}

    def counting(manifest_path, targets, vault_index=None):
        calls["count"] += 1
        return run_validate(manifest_path, targets, vault_index=vault_index)

    monkeypatch.setattr("okfoo.cache.run_validate", counting)

    first, first_code = run_validate_cached(manifest, [bundle], cache_path=cache_path)
    second, second_code = run_validate_cached(manifest, [bundle], cache_path=cache_path)
    assert calls["count"] == 1
    assert first_code == second_code
    assert [(d.code, d.file) for d in first] == [(d.code, d.file) for d in second]
    assert cache_path.exists()

    path = bundle / "one.md"
    path.write_text(
        "---\ntype: Note\ntitle: One\n---\n\nchanged body\n", encoding="utf-8"
    )
    os.utime(path, (1, 1))
    run_validate_cached(manifest, [bundle], cache_path=cache_path)
    assert calls["count"] == 2


def test_validation_cache_bypass(bundle: Path, tmp_path: Path, monkeypatch) -> None:
    manifest = bundle / "okf-base.yaml"
    cache_path = tmp_path / "cache.json"
    calls = {"count": 0}

    def counting(manifest_path, targets, vault_index=None):
        calls["count"] += 1
        return run_validate(manifest_path, targets, vault_index=vault_index)

    monkeypatch.setattr("okfoo.cache.run_validate", counting)
    run_validate_cached(manifest, [bundle], cache_path=cache_path)
    run_validate_cached(manifest, [bundle], cache_path=cache_path, use_cache=False)
    assert calls["count"] == 2


def test_cache_key_changes_with_manifest(bundle: Path) -> None:
    manifest = bundle / "okf-base.yaml"
    first = cache_key(manifest, [bundle])
    manifest.write_text(
        manifest.read_text(encoding="utf-8") + "\n# changed\n", encoding="utf-8"
    )
    assert cache_key(manifest, [bundle]) != first
```
