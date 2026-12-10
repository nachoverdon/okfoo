---
type: Source
title: test_cli_extra.py
description: Source file tests/test_cli_extra.py (python).
resource: /tests/test_cli_extra.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /tests/test_cli_extra.py
  title: tests/test_cli_extra.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: 523ef75a67ffca7c5de09c5ef9517b596fd57745a16ad3c25782b38d3c635230
okf_id: okf_8d8b73cf7f906656835edc86de12c4d3
---

# Overview

Auto-generated concept for `tests/test_cli_extra.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_cli_extra.py` |
| Bytes | 3900 |
| Lines | 142 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_run` | 10 |
| function | `test_cli_note_feedback_log` | 15 |
| function | `test_cli_capture_validation_error` | 57 |
| function | `test_cli_vector_index_and_status` | 76 |
| function | `test_cli_doctor` | 95 |
| function | `test_cli_agent_plan_apply_remove` | 110 |
| function | `test_cli_manifest_context_memory` | 118 |
| function | `test_cli_watch_once` | 130 |
| function | `test_cli_validate_strict` | 136 |

## API Documentation

````text
[module] test_cli_extra

CLI coverage for capture, vector, doctor, agent and tool commands.
````

## Content

Excerpt of `tests/test_cli_extra.py` (captured at generation).

```python
"""CLI coverage for capture, vector, doctor, agent and tool commands."""

from __future__ import annotations

from pathlib import Path

from okfoo.cli import build_parser


def _run(argv: list[str]) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


def test_cli_note_feedback_log(bundle: Path, capsys) -> None:
    assert (
        _run(
            [
                "note",
                "--title",
                "Retry",
                "--body",
                "Use backoff.",
                "--key",
                "c1",
                "--bundle",
                str(bundle),
            ]
        )
        == 0
    )
    assert "created" in capsys.readouterr().out

    assert (
        _run(
            [
                "feedback",
                "--title",
                "Feedback",
                "--body",
                "Good.",
                "--key",
                "c2",
                "--bundle",
                str(bundle),
            ]
        )
        == 0
    )
    assert (
        _run(["log", "--entry", "Captured.", "--key", "c3", "--bundle", str(bundle)])
        == 0
    )
    assert (bundle / "log.md").exists()


def test_cli_capture_validation_error(bundle: Path) -> None:
    assert (
        _run(
            [
                "note",
                "--title",
                "Bad",
                "--body",
                "Body",
                "--key",
                "bad key",
                "--bundle",
                str(bundle),
            ]
        )
        == 1
    )


def test_cli_vector_index_and_status(bundle: Path) -> None:
    assert _run(["vector", "index", "--bundle", str(bundle), "--embedder", "hash"]) == 0
    assert _run(["vector", "status", "--bundle", str(bundle)]) == 0
    assert (
        _run(
            [
                "vector",
                "index",
                "--bundle",
                str(bundle),
                "--embedder",
                "hash",
                "--incremental",
            ]
        )
        == 0
    )


def test_cli_doctor(bundle: Path) -> None:
    code = _run(
        [
            "doctor",
            "--repo",
            str(bundle.parent),
            "--manifest",
            str(bundle / "okf-base.yaml"),
            "--bundle",
            str(bundle),
        ]
    )
    assert code == 0


def test_cli_agent_plan_apply_remove(tmp_path: Path) -> None:
    assert _run(["agent", "plan", "--repo", str(tmp_path)]) == 0
    assert _run(["agent", "apply", "--repo", str(tmp_path)]) == 0
    assert (tmp_path / ".mcp.json").exists()
    assert _run(["agent", "status", "--repo", str(tmp_path)]) == 0
    assert _run(["agent", "remove", "--repo", str(tmp_path)]) == 0


def test_cli_manifest_context_memory(bundle: Path, capsys) -> None:
    assert _run(["manifest", "--bundle", str(bundle), "--limit", "1"]) == 0
    out = capsys.readouterr().out
    assert "1 total" in out or "total" in out

    assert _run(["context", "--refs", "one", "--bundle", str(bundle)]) == 0
    assert "Body about caching" in capsys.readouterr().out

    assert _run(["memory", "check", "--query", "caching", "--bundle", str(bundle)]) == 0
    assert "possible_duplicate" in capsys.readouterr().out


def test_cli_watch_once(tmp_path: Path) -> None:
    (tmp_path / "app.py").write_text("x = 1\n", encoding="utf-8")
    assert _run(["watch", "--repo", str(tmp_path), "--once", "--quiet"]) == 0
    assert (tmp_path / ".okf" / "knowledge" / "app.py.md").exists()


def test_cli_validate_strict(bundle: Path) -> None:
    (bundle / "one.md").write_text(
        "---\ntype: Note\nunknown_field: value\n---\n\nBody.\n", encoding="utf-8"
    )
    manifest = str(bundle / "okf-base.yaml")
    assert _run(["validate", "--manifest", manifest, str(bundle)]) == 0
    assert _run(["validate", "--manifest", manifest, str(bundle), "--strict"]) == 1
```
