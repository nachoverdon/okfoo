---
type: Source
title: test_graph_export.py
description: Source file tests/test_graph_export.py (python).
resource: /tests/test_graph_export.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /tests/test_graph_export.py
  title: tests/test_graph_export.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: 3f4226a08e975c0d8f6db7816402ffbd8fc4619d468297be1b3246fafdd34a06
okf_id: okf_903478102dc854a657f34e8d5fa82344
---

# Overview

Auto-generated concept for `tests/test_graph_export.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_graph_export.py` |
| Bytes | 1882 |
| Lines | 63 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_run` | 11 |
| function | `test_graph_json` | 16 |
| function | `test_graph_dot_and_mermaid` | 25 |
| function | `test_export_jsonl` | 37 |
| function | `test_export_to_file` | 46 |

## API Documentation

````text
[module] test_graph_export

Tests for graph and export commands.
````

## Content

Excerpt of `tests/test_graph_export.py` (captured at generation).

```python
"""Tests for graph and export commands."""

from __future__ import annotations

import json
from pathlib import Path

from okfoo.cli import build_parser


def _run(argv: list[str]) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


def test_graph_json(bundle: Path, capsys) -> None:
    assert _run(["graph", "--bundle", str(bundle), "--format", "json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["nodes"]
    assert any(
        edge["source"] == "two" and edge["target"] == "one" for edge in payload["edges"]
    )


def test_graph_dot_and_mermaid(bundle: Path, capsys) -> None:
    assert _run(["graph", "--bundle", str(bundle), "--format", "dot"]) == 0
    dot = capsys.readouterr().out
    assert "digraph okf" in dot
    assert '"two" -> "one"' in dot

    assert _run(["graph", "--bundle", str(bundle), "--format", "mermaid"]) == 0
    mermaid = capsys.readouterr().out
    assert mermaid.startswith("graph LR")
    assert "-->" in mermaid


def test_export_jsonl(bundle: Path, capsys) -> None:
    assert _run(["export", "--bundle", str(bundle), "--format", "jsonl"]) == 0
    lines = [line for line in capsys.readouterr().out.splitlines() if line]
    assert len(lines) == 2
    records = [json.loads(line) for line in lines]
    assert {record["path"] for record in records} == {"one", "two"}
    assert all("body" in record for record in records)


def test_export_to_file(bundle: Path, tmp_path: Path) -> None:
    output = tmp_path / "export.json"
    assert (
        _run(
            [
                "export",
                "--bundle",
                str(bundle),
                "--format",
                "json",
                "--output",
                str(output),
            ]
        )
        == 0
    )
    data = json.loads(output.read_text(encoding="utf-8"))
    assert len(data) == 2
```
