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
