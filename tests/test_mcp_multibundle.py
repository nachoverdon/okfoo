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
