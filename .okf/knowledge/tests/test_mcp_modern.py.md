---
type: Source
title: test_mcp_modern.py
description: Source file tests/test_mcp_modern.py (python).
resource: /tests/test_mcp_modern.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T14:52:59+00:00'
sources:
- id: source
  resource: /tests/test_mcp_modern.py
  title: tests/test_mcp_modern.py
  last_modified: '2026-12-10T14:52:59+00:00'
x-okfoo-source-hash: a6cbbab1da4260c04e196a7111aab9f72fdf0d285793e48d8d58769ffa498355
---

# Overview

Auto-generated concept for `tests/test_mcp_modern.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_mcp_modern.py` |
| Bytes | 5767 |
| Lines | 175 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_meta` | 17 |
| function | `_modern` | 28 |
| function | `_text` | 40 |
| function | `test_modern_discover` | 44 |
| function | `test_modern_tools_list_and_call` | 56 |
| function | `test_modern_meta_validation` | 75 |
| function | `test_modern_skills_extension` | 101 |
| function | `test_modern_resources` | 118 |
| function | `test_modern_unimplemented_and_unknown` | 134 |
| function | `test_dual_era_rejection` | 146 |
| function | `test_modern_notification_returns_none` | 167 |

## API Documentation

````text
[module] test_mcp_modern

Tests for the modern (2026-07-28) MCP era and dual-era dispatch.
````

## Content

Excerpt of `tests/test_mcp_modern.py` (captured at generation).

```python
"""Tests for the modern (2026-07-28) MCP era and dual-era dispatch."""

from __future__ import annotations

import json
from pathlib import Path

from okfoo.mcp import (
    MODERN_PROTOCOL_VERSION,
    SKILL_URI,
    SKILLS_EXTENSION_ID,
    ServerState,
    handle_request,
)


def _meta(*, skills: bool = False, version: str = MODERN_PROTOCOL_VERSION) -> dict:
    capabilities: dict = {}
    if skills:
        capabilities["extensions"] = {SKILLS_EXTENSION_ID: {}}
    return {
        "io.modelcontextprotocol/protocolVersion": version,
        "io.modelcontextprotocol/clientCapabilities": capabilities,
        "io.modelcontextprotocol/clientInfo": {"name": "test", "version": "1"},
    }


def _modern(bundle: Path, method: str, params: dict | None = None, **meta) -> dict:
    request_params = dict(params or {})
    request_params["_meta"] = _meta(**meta)
    response = handle_request(
        bundle,
        {"jsonrpc": "2.0", "id": 1, "method": method, "params": request_params},
        state=ServerState(),
    )
    assert response is not None
    return response


def _text(response: dict) -> str:
    return response["result"]["content"][0]["text"]


def test_modern_discover(bundle: Path) -> None:
    response = _modern(bundle, "server/discover")
    result = response["result"]
    assert result["resultType"] == "complete"
    assert result["supportedVersions"] == [MODERN_PROTOCOL_VERSION]
    assert SKILLS_EXTENSION_ID in result["capabilities"]["extensions"]
    assert result["ttlMs"] == 300000
    assert result["cacheScope"] == "private"
    server_info = result["_meta"]["io.modelcontextprotocol/serverInfo"]
    assert server_info["name"] == "okfoo"


def test_modern_tools_list_and_call(bundle: Path) -> None:
    listing = _modern(bundle, "tools/list")
    names = {tool["name"] for tool in listing["result"]["tools"]}
    assert {"okfoo_search", "okfoo_note"} <= names
    assert listing["result"]["ttlMs"] == 300000

    call = _modern(
        bundle,
        "tools/call",
        {"name": "okfoo_search", "arguments": {"query": "caching"}},
    )
    result = call["result"]
    assert result["resultType"] == "complete"
    assert result["isError"] is False
    assert "ttlMs" not in result  # tools/call is non-cacheable
    payload = json.loads(_text(call))
    assert payload["hits"]


def test_modern_meta_validation(bundle: Path) -> None:
    state = ServerState(era="modern")
    missing = handle_request(
        bundle,
        {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}},
        state=state,
    )
    assert missing is not None
    assert missing["error"]["code"] == -32602

    wrong = handle_request(
        bundle,
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list",
            "params": {"_meta": _meta(version="2025-01-01")},
        },
        state=state,
    )
    assert wrong is not None
    assert wrong["error"]["code"] == -32022
    assert wrong["error"]["data"]["supported"] == [MODERN_PROTOCOL_VERSION]
    assert wrong["error"]["data"]["requested"] == "2025-01-01"


def test_modern_skills_extension(bundle: Path) -> None:
    denied = _modern(bundle, "skills/list")
    assert denied["error"]["code"] == -32021
    assert denied["error"]["data"]["requiredCapability"] == SKILLS_EXTENSION_ID

    allowed = _modern(bundle, "skills/list", skills=True)
    skills = allowed["result"]["skills"]
    assert skills[0]["uri"] == SKILL_URI
    assert allowed["result"]["ttlMs"] == 300000

    get = _modern(bundle, "skills/get", {"uri": SKILL_URI}, skills=True)
    assert get["result"]["skill"]["uri"] == SKILL_URI

    missing = _modern(bundle, "skills/get", {"uri": "skill://nope"}, skills=True)
    assert missing["error"]["code"] == -32602


def test_modern_resources(bundle: Path) -> None:
    listing = _modern(bundle, "resources/list")
    assert listing["result"]["resources"][0]["uri"] == SKILL_URI

    read = _modern(bundle, "resources/read", {"uri": SKILL_URI})
    skill_text = read["result"]["contents"][0]["text"]
    assert skill_text.startswith("---\nname: okfoo\n")
    assert "okfoo agent skill" in skill_text

    unsupported = _modern(bundle, "resources/read", {"uri": "file:///etc/passwd"})
    assert unsupported["error"]["code"] == -32602

    unknown = _modern(bundle, "resources/read", {"uri": "skill://nope"})
    assert unknown["error"]["code"] == -32602


def test_modern_unimplemented_and_unknown(bundle: Path) -> None:
    for method in ("prompts/list", "prompts/get", "ping"):
        response = _modern(bundle, method)
        assert response["error"]["code"] == -32601

    unknown = _modern(bundle, "tools/call", {"name": "nope", "arguments": {}})
    assert unknown["error"]["code"] == -32601

    method = _modern(bundle, "nope")
    assert method["error"]["code"] == -32601


def test_dual_era_rejection(bundle: Path) -> None:
    legacy = ServerState(era="legacy")
    response = handle_request(
        bundle,
        {"jsonrpc": "2.0", "id": 1, "method": "server/discover", "params": {}},
        state=legacy,
    )
    assert response is not None
    assert response["error"]["code"] == -32600
    assert "not available in legacy era" in response["error"]["message"]

    unselected = ServerState()
    response = handle_request(
        bundle,
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
        state=unselected,
    )
    assert response is not None
    assert response["error"]["code"] == -32600


def test_modern_notification_returns_none(bundle: Path) -> None:
    assert (
        handle_request(
            bundle,
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            state=ServerState(),
        )
        is None
    )
```
