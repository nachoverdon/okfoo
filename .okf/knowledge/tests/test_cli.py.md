---
type: Source
title: test_cli.py
description: Source file tests/test_cli.py (python).
resource: /tests/test_cli.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T12:20:24+00:00'
sources:
- id: source
  resource: /tests/test_cli.py
  title: tests/test_cli.py
  last_modified: '2026-12-10T12:20:24+00:00'
x-okfoo-source-hash: 75cd71d5a8668fbe42a307ff43f49de65304cc4102737b6ce3d1f17609889d84
okf_id: okf_6fcfb87b62a954939cca72e0b9c5c035
---

# Overview

Auto-generated concept for `tests/test_cli.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_cli.py` |
| Bytes | 1305 |
| Lines | 42 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_run` | 10 |
| function | `test_init_creates_bundle_and_manifest` | 15 |
| function | `test_validate_cli_on_fixture` | 22 |
| function | `test_validate_manifest_cli` | 27 |
| function | `test_status_and_search_cli` | 31 |
| function | `test_audit_cli` | 41 |

## API Documentation

````text
[module] test_cli

Smoke tests for the unified CLI handlers.
````

## Content

Excerpt of `tests/test_cli.py` (captured at generation).

```python
"""Smoke tests for the unified CLI handlers."""

from __future__ import annotations

from pathlib import Path

from okfoo.cli import build_parser


def _run(argv: list[str]) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


def test_init_creates_bundle_and_manifest(tmp_path: Path) -> None:
    assert _run(["init", "--dir", str(tmp_path)]) == 0
    assert (tmp_path / "okf-base.yaml").exists()
    assert "API:" in (tmp_path / "okf-base.yaml").read_text(encoding="utf-8")
    assert (tmp_path / ".okf" / "knowledge" / "index.md").exists()


def test_validate_cli_on_fixture(bundle: Path) -> None:
    code = _run(["validate", "--manifest", str(bundle / "okf-base.yaml"), str(bundle)])
    assert code == 0


def test_validate_manifest_cli(bundle: Path) -> None:
    assert _run(["validate-manifest", str(bundle / "okf-base.yaml")]) == 0


def test_status_and_search_cli(bundle: Path, capsys) -> None:
    assert _run(["status", "--bundle", str(bundle)]) == 0
    out = capsys.readouterr().out
    assert "Concepts: 2" in out

    assert _run(["search", "caching", "--bundle", str(bundle)]) == 0
    out = capsys.readouterr().out
    assert "One" in out


def test_audit_cli(bundle: Path) -> None:
    assert _run(["audit", "--manifest", str(bundle / "okf-base.yaml")]) == 0
```
