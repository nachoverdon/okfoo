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
  at: '2026-12-10T14:50:57+00:00'
sources:
- id: source
  resource: /tests/test_cli.py
  title: tests/test_cli.py
  last_modified: '2026-12-10T14:50:57+00:00'
x-okfoo-source-hash: 193d18ac55c62529923beaacca822bdbe0b0b07c716e15cddb84b7067af5570d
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
| Bytes | 2808 |
| Lines | 95 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_run` | 10 |
| function | `test_init_creates_bundle_and_manifest` | 15 |
| function | `test_sync_filter_flags_parse` | 22 |
| function | `test_sync_verbose_lists_skipped_binary` | 42 |
| function | `test_validate_cli_on_fixture` | 66 |
| function | `test_validate_output_is_ascii` | 71 |
| function | `test_validate_manifest_cli` | 80 |
| function | `test_status_and_search_cli` | 84 |
| function | `test_audit_cli` | 94 |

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


def test_sync_filter_flags_parse() -> None:
    args = build_parser().parse_args(
        [
            "sync",
            "--exclude",
            "vendor",
            "--exclude",
            "*.tmp",
            "--include",
            "vendor/keep.py",
            "--no-gitignore",
            "--verbose",
        ]
    )
    assert args.exclude == ["vendor", "*.tmp"]
    assert args.include == ["vendor/keep.py"]
    assert args.gitignore is False
    assert args.verbose is True


def test_sync_verbose_lists_skipped_binary(tmp_path: Path, capsys) -> None:
    (tmp_path / "keep.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "capture.dat").write_bytes(b"header\x00payload")
    output = tmp_path / ".okf" / "knowledge"
    state = tmp_path / ".okf" / "state.json"
    code = _run(
        [
            "sync",
            "--repo",
            str(tmp_path),
            "--output",
            str(output),
            "--state",
            str(state),
            "--verbose",
        ]
    )
    assert code == 0
    captured = capsys.readouterr().out
    assert "Skipped:" in captured
    assert "capture.dat" in captured
    assert not (output / "capture.dat.md").exists()


def test_validate_cli_on_fixture(bundle: Path) -> None:
    code = _run(["validate", "--manifest", str(bundle / "okf-base.yaml"), str(bundle)])
    assert code == 0


def test_validate_output_is_ascii(bundle: Path, capsys) -> None:
    assert (
        _run(["validate", "--manifest", str(bundle / "okf-base.yaml"), str(bundle)])
        == 0
    )
    output = capsys.readouterr().out
    output.encode("ascii")  # must not crash on a Windows cp1252 console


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
