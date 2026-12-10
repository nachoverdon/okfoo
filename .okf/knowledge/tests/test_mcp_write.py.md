---
type: Source
title: test_mcp_write.py
description: Source file tests/test_mcp_write.py (python).
resource: /tests/test_mcp_write.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T14:52:59+00:00'
sources:
- id: source
  resource: /tests/test_mcp_write.py
  title: tests/test_mcp_write.py
  last_modified: '2026-12-10T14:52:59+00:00'
x-okfoo-source-hash: 157e80b0bac7ddbe5b7777203744154368e03a463f6a1f8d7d158a43870a1888
okf_id: okf_3eb8d1fad635295fdd033514f7cca0f2
---

# Overview

Auto-generated concept for `tests/test_mcp_write.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_mcp_write.py` |
| Bytes | 6268 |
| Lines | 222 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_call` | 13 |
| function | `test_tools_list_includes_capture` | 28 |
| function | `test_mcp_note_is_idempotent` | 37 |
| function | `test_mcp_feedback_and_log` | 52 |
| function | `test_mcp_capture_rejects_bad_key` | 69 |
| function | `test_mcp_notification_returns_none` | 86 |
| function | `test_mcp_unknown_method_and_tool` | 96 |
| function | `test_mcp_serve_stdio` | 116 |
| function | `test_mcp_skill_resource` | 134 |
| function | `test_mcp_prompts` | 175 |

## API Documentation

````text
[module] test_mcp_write

Tests for MCP durable-capture tools.
````

## Content

Excerpt of `tests/test_mcp_write.py` (captured at generation).

```python
"""Tests for MCP durable-capture tools."""

from __future__ import annotations

import io
import json
import sys
from pathlib import Path

from okfoo.mcp import handle_request, serve


def _call(bundle: Path, name: str, arguments: dict) -> dict:
    response = handle_request(
        bundle,
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {"name": name, "arguments": arguments},
        },
    )
    assert response is not None
    payload = json.loads(response["result"]["content"][0]["text"])
    return payload


def test_tools_list_includes_capture(bundle: Path) -> None:
    response = handle_request(
        bundle, {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}
    )
    assert response is not None
    names = {tool["name"] for tool in response["result"]["tools"]}
    assert {"okfoo_note", "okfoo_feedback", "okfoo_log"} <= names


def test_mcp_note_is_idempotent(bundle: Path) -> None:
    args = {
        "title": "MCP note",
        "body": "Captured over MCP.",
        "idempotency_key": "mcp-note-1",
    }
    first = _call(bundle, "okfoo_note", args)
    assert first["created"] is True
    assert Path(first["path"]).exists()

    second = _call(bundle, "okfoo_note", args)
    assert second["created"] is False
    assert second["path"] == first["path"]


def test_mcp_feedback_and_log(bundle: Path) -> None:
    feedback = _call(
        bundle,
        "okfoo_feedback",
        {
            "title": "Feedback",
            "body": "Useful results.",
            "idempotency_key": "mcp-fb-1",
        },
    )
    assert feedback["created"] is True

    log = _call(bundle, "okfoo_log", {"entry": "Captured a note."})
    assert log["created"] is True
    assert "Captured a note." in Path(log["path"]).read_text(encoding="utf-8")


def test_mcp_capture_rejects_bad_key(bundle: Path) -> None:
    response = handle_request(
        bundle,
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": "okfoo_note",
                "arguments": {"title": "x", "body": "y", "idempotency_key": "bad key"},
            },
        },
    )
    assert response is not None
    assert response["result"]["isError"] is True


def test_mcp_notification_returns_none(bundle: Path) -> None:
    assert (
        handle_request(
            bundle,
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
        )
        is None
    )


def test_mcp_unknown_method_and_tool(bundle: Path) -> None:
    unknown_method = handle_request(
        bundle, {"jsonrpc": "2.0", "id": 1, "method": "nope"}
    )
    assert unknown_method is not None
    assert unknown_method["error"]["code"] == -32601

    unknown_tool = handle_request(
        bundle,
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {"name": "nope", "arguments": {}},
        },
    )
    assert unknown_tool is not None
    assert unknown_tool["error"]["code"] == -32602


def test_mcp_serve_stdio(bundle: Path, monkeypatch) -> None:
    monkeypatch.setattr(
        sys,
        "stdin",
        io.StringIO(
            '{"jsonrpc":"2.0","id":1,"method":"initialize"}\n'
            '{"jsonrpc":"2.0","id":2,"method":"ping"}\n\nnot-json\n'
        ),
    )
    out = io.StringIO()
    monkeypatch.setattr(sys, "stdout", out)
    serve(bundle)
    lines = out.getvalue().strip().splitlines()
    assert json.loads(lines[0])["result"]["protocolVersion"] == "2024-11-05"
    assert json.loads(lines[1])["result"] == {}
    assert json.loads(lines[2])["error"]["code"] == -32700


def test_mcp_skill_resource(bundle: Path) -> None:
    from okfoo.mcp import SKILL_URI

    init = handle_request(bundle, {"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    assert init is not None
    assert "resources" in init["result"]["capabilities"]
    assert "prompts" in init["result"]["capabilities"]

    listing = handle_request(
        bundle, {"jsonrpc": "2.0", "id": 2, "method": "resources/list"}
    )
    assert listing is not None
    assert listing["result"]["resources"][0]["uri"] == SKILL_URI

    read = handle_request(
        bundle,
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "resources/read",
            "params": {"uri": SKILL_URI},
        },
    )
    assert read is not None
    skill_text = read["result"]["contents"][0]["text"]
    assert skill_text.startswith("---\nname: okfoo\n")
    assert "okfoo agent skill" in skill_text

    missing = handle_request(
        bundle,
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "resources/read",
            "params": {"uri": "skill://nope"},
        },
    )
    assert missing is not None
    assert missing["error"]["code"] == -32602


def test_mcp_prompts(bundle: Path) -> None:
    listing = handle_request(
        bundle, {"jsonrpc": "2.0", "id": 1, "method": "prompts/list"}
    )
    assert listing is not None
    names = {prompt["name"] for prompt in listing["result"]["prompts"]}
    assert {"okfoo-query", "okfoo-workflow"} <= names

    query = handle_request(
        bundle,
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "prompts/get",
            "params": {
                "name": "okfoo-query",
                "arguments": {"question": "How does validation work?"},
            },
        },
    )
    assert query is not None
    assert (
        "How does validation work?" in query["result"]["messages"][0]["content"]["text"]
    )

    workflow = handle_request(
        bundle,
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "prompts/get",
            "params": {"name": "okfoo-workflow"},
        },
    )
    assert workflow is not None
    assert "okfoo agent skill" in workflow["result"]["messages"][0]["content"]["text"]

    missing = handle_request(
        bundle,
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "prompts/get",
            "params": {"name": "nope"},
        },
    )
    assert missing is not None
    assert missing["error"]["code"] == -32602
```
