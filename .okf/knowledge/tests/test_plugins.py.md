---
type: Source
title: test_plugins.py
description: Source file tests/test_plugins.py (python).
resource: /tests/test_plugins.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T10:41:19+00:00'
sources:
- id: source
  resource: /tests/test_plugins.py
  title: tests/test_plugins.py
  last_modified: '2026-12-10T10:41:19+00:00'
x-okfoo-source-hash: 289b3ff36b5d0faaf5751825b327f96e52f104ce9e93341a3205b2e647004e2d
---

# Overview

Auto-generated concept for `tests/test_plugins.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_plugins.py` |
| Bytes | 3677 |
| Lines | 127 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_clean_registry` | 18 |
| function | `test_plugin_importer_and_embedder` | 24 |
| function | `test_plugin_mcp_tool` | 42 |
| function | `test_load_plugins_from_entry_point` | 72 |
| function | `test_plugin_errors_are_isolated` | 91 |
| function | `test_example_adoc_plugin` | 104 |

## API Documentation

````text
[module] test_plugins

Tests for the plugin registry and entry-point loading.
````

## Content

Excerpt of `tests/test_plugins.py` (captured at generation).

```python
"""Tests for the plugin registry and entry-point loading."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

from okfoo.embeddings import HashingEmbedder, get_embedder
from okfoo.importer import convert
from okfoo.mcp import handle_request
from okfoo.plugins import PluginRegistry, load_plugins, reset_plugins


@pytest.fixture(autouse=True)
def _clean_registry():
    reset_plugins()
    yield
    reset_plugins()


def test_plugin_importer_and_embedder(tmp_path: Path) -> None:
    registry = reset_plugins()
    registry.register_importer(
        ".foo", lambda path: (path.read_text(encoding="utf-8"), path.stem, [])
    )
    registry.register_embedder("custom", lambda: HashingEmbedder("custom", 8))

    path = tmp_path / "a.foo"
    path.write_text("hello", encoding="utf-8")
    markdown, title, _ = convert(path)
    assert markdown == "hello"
    assert title == "a"

    embedder = get_embedder("custom")
    assert embedder.name == "custom"
    assert embedder.dimension == 8


def test_plugin_mcp_tool(bundle: Path) -> None:
    registry = reset_plugins()
    registry.register_mcp_tool(
        "plugin_echo",
        "Echo text.",
        {"type": "object", "properties": {"text": {"type": "string"}}},
        lambda _bundle, args: {"echo": args.get("text", "")},
    )

    listing = handle_request(
        bundle, {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}
    )
    assert listing is not None
    names = {tool["name"] for tool in listing["result"]["tools"]}
    assert "plugin_echo" in names

    call = handle_request(
        bundle,
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {"name": "plugin_echo", "arguments": {"text": "hi"}},
        },
    )
    assert call is not None
    payload = json.loads(call["result"]["content"][0]["text"])
    assert payload["echo"] == "hi"


def test_load_plugins_from_entry_point(monkeypatch) -> None:
    class FakePlugin:
        name = "fake"

        def register(self, registry: PluginRegistry) -> None:
            registry.register_importer(".bar", lambda path: ("bar", path.stem, []))

    class FakeEntryPoint:
        name = "fake"

        def load(self):
            return FakePlugin()

    monkeypatch.setattr("okfoo.plugins.entry_points", lambda: [FakeEntryPoint()])
    registry = load_plugins()
    assert ".bar" in registry.importers
    assert registry.errors == []


def test_plugin_errors_are_isolated(monkeypatch) -> None:
    class BrokenEntryPoint:
        name = "broken"

        def load(self):
            raise RuntimeError("boom")

    monkeypatch.setattr("okfoo.plugins.entry_points", lambda: [BrokenEntryPoint()])
    registry = load_plugins()
    assert registry.errors
    assert "broken" in registry.errors[0]


def test_example_adoc_plugin(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    module_path = (
        root
        / "examples"
        / "plugins"
        / "okfoo-adoc"
        / "src"
        / "okfoo_adoc"
        / "__init__.py"
    )
    spec = importlib.util.spec_from_file_location("okfoo_adoc_example", module_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    registry = reset_plugins()
    module.plugin.register(registry)
    source = tmp_path / "chapter.adoc"
    source.write_text("= Title\n\nBody text.\n", encoding="utf-8")
    markdown, title, _ = convert(source)
    assert title == "Title"
    assert "# Title" in markdown
    assert get_embedder("hash-8").dimension == 8
```
