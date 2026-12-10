---
type: Source
title: test_mcp_multibundle.py
description: Source file tests/test_mcp_multibundle.py (python).
resource: /tests/test_mcp_multibundle.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T11:50:03+00:00'
sources:
- id: source
  resource: /tests/test_mcp_multibundle.py
  title: tests/test_mcp_multibundle.py
  last_modified: '2026-12-10T11:50:03+00:00'
x-okfoo-source-hash: 2f68a57598d56519f51237126bbfc72f15dadc25f645fcc8e5d7f57c13985fb3
---

# Overview

Auto-generated concept for `tests/test_mcp_multibundle.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_mcp_multibundle.py` |
| Bytes | 2041 |
| Lines | 64 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_second_bundle` | 12 |
| function | `_call` | 21 |
| function | `test_tools_advertise_bundle_argument` | 35 |
| function | `test_multibundle_selects_by_name` | 44 |
| function | `test_multibundle_unknown_name_is_a_tool_error` | 59 |

## API Documentation

````text
[module] test_mcp_multibundle

Tests for multi-bundle MCP serving.
````

## Content

Excerpt of `tests/test_mcp_multibundle.py` (captured at generation).

```python
"""Tests for multi-bundle MCP serving."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from okfoo.mcp import handle_request


def _second_bundle(source: Path, destination: Path) -> Path:
    shutil.copytree(source, destination)
    (destination / "one.md").write_text(
        "---\ntype: Note\ntitle: Second concept\n---\n\nunique needle text\n",
        encoding="utf-8",
    )
    return destination


def _call(bundle, name: str, arguments: dict) -> dict:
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
    return response


def test_tools_advertise_bundle_argument(bundle: Path) -> None:
    response = handle_request(
        bundle, {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}
    )
    assert response is not None
    for tool in response["result"]["tools"]:
        assert "bundle" in tool["inputSchema"]["properties"]


def test_multibundle_selects_by_name(bundle: Path, tmp_path: Path) -> None:
    second = _second_bundle(bundle, tmp_path / "second")
    bundles = {"main": bundle, "second": second}

    response = _call(bundles, "okfoo_search", {"query": "needle", "bundle": "second"})
    payload = json.loads(response["result"]["content"][0]["text"])
    assert payload["hits"]
    assert payload["hits"][0]["path"] == "one"

    response = _call(bundles, "okfoo_search", {"query": "caching"})
    payload = json.loads(response["result"]["content"][0]["text"])
    assert payload["hits"]
    assert "unique needle" not in payload["hits"][0].get("snippet", "")


def test_multibundle_unknown_name_is_a_tool_error(bundle: Path) -> None:
    response = _call(
        {"main": bundle}, "okfoo_search", {"query": "caching", "bundle": "nope"}
    )
    assert response["result"]["isError"] is True
    assert "unknown bundle" in response["result"]["content"][0]["text"]
```
