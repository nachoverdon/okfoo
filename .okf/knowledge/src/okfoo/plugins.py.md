---
type: Source
title: plugins.py
description: Source file src/okfoo/plugins.py (python).
resource: /src/okfoo/plugins.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T10:41:19+00:00'
sources:
- id: source
  resource: /src/okfoo/plugins.py
  title: src/okfoo/plugins.py
  last_modified: '2026-12-10T10:41:19+00:00'
x-okfoo-source-hash: 77b779761236e0e2398475d573fbb195d1f1489203b8d03040d59e245ea7bdf4
---

# Overview

Auto-generated concept for `src/okfoo/plugins.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/plugins.py` |
| Bytes | 4718 |
| Lines | 158 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `Plugin` | 31 |
| method | `Plugin.name` | 35 |
| method | `Plugin.register` | 37 |
| class | `PluginTool` | 41 |
| class | `PluginRegistry` | 51 |
| method | `PluginRegistry.register_importer` | 60 |
| method | `PluginRegistry.register_embedder` | 66 |
| method | `PluginRegistry.register_mcp_tool` | 71 |
| function | `load_plugins` | 91 |
| function | `get_registry` | 131 |
| function | `reset_plugins` | 140 |

## API Documentation

````text
[module] plugins

Plugin registry and entry-point loading.

Third-party packages can extend okfoo without modifying the core by declaring
an entry point in the ``okfoo.plugins`` group. The entry point may resolve to:

* a :class:`Plugin` instance with a ``register(registry)`` method, or
* a class/callable that takes the registry.

Plugins can register document importers, embedders and MCP tools. Failures are
isolated and recorded in :attr:`PluginRegistry.errors` so ``okfoo doctor`` can
report them.

[class] Plugin

A plugin entry point.

[class] PluginTool

An MCP tool contributed by a plugin.

[class] PluginRegistry

Mutable registry populated by plugins.

[method] PluginRegistry.register_importer

Register a converter for an extension (for example ``".adoc"``).

[method] PluginRegistry.register_embedder

Register an embedder factory under a name.

[method] PluginRegistry.register_mcp_tool

Register an MCP tool.

[function] load_plugins

Load entry points from the ``okfoo.plugins`` group.

Args:
    registry: Optional registry to populate (a fresh one by default).

Returns:
    The populated registry; plugin exceptions are recorded in ``errors``.

[function] get_registry

Return the process-wide registry, loading plugins once.

[function] reset_plugins

Replace the process-wide registry (primarily for tests).
````

## Content

Excerpt of `src/okfoo/plugins.py` (captured at generation).

```python
"""Plugin registry and entry-point loading.

Third-party packages can extend okfoo without modifying the core by declaring
an entry point in the ``okfoo.plugins`` group. The entry point may resolve to:

* a :class:`Plugin` instance with a ``register(registry)`` method, or
* a class/callable that takes the registry.

Plugins can register document importers, embedders and MCP tools. Failures are
isolated and recorded in :attr:`PluginRegistry.errors` so ``okfoo doctor`` can
report them.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from importlib.metadata import entry_points
from pathlib import Path
from typing import Any, Protocol, runtime_checkable

from beartype import beartype

IMPORTER = Callable[[Path], tuple[str, str, list[str]]]
EMBEDDER_FACTORY = Callable[[], Any]
MCP_HANDLER = Callable[[Path, dict[str, Any]], dict[str, Any]]
PLUGIN_API_VERSION = 1


@runtime_checkable
class Plugin(Protocol):
    """A plugin entry point."""

    @property
    def name(self) -> str: ...

    def register(self, registry: PluginRegistry) -> None: ...


@dataclass
class PluginTool:
    """An MCP tool contributed by a plugin."""

    name: str
    description: str
    input_schema: dict[str, Any]
    handler: MCP_HANDLER


@dataclass
class PluginRegistry:
    """Mutable registry populated by plugins."""

    importers: dict[str, IMPORTER] = field(default_factory=dict)
    embedders: dict[str, EMBEDDER_FACTORY] = field(default_factory=dict)
    tools: dict[str, PluginTool] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)

    @beartype
    def register_importer(self, extension: str, converter: IMPORTER) -> None:
        """Register a converter for an extension (for example ``".adoc"``)."""
        extension = extension if extension.startswith(".") else f".{extension}"
        self.importers[extension.lower()] = converter

    @beartype
    def register_embedder(self, name: str, factory: EMBEDDER_FACTORY) -> None:
        """Register an embedder factory under a name."""
        self.embedders[name] = factory

    @beartype
    def register_mcp_tool(
        self,
        name: str,
        description: str,
        input_schema: dict[str, Any],
        handler: MCP_HANDLER,
    ) -> None:
        """Register an MCP tool."""
        self.tools[name] = PluginTool(
            name=name,
            description=description,
            input_schema=input_schema,
            handler=handler,
        )


_REGISTRY: PluginRegistry | None = None


@beartype
def load_plugins(registry: PluginRegistry | None = None) -> PluginRegistry:
    """Load entry points from the ``okfoo.plugins`` group.

    Args:
        registry: Optional registry to populate (a fresh one by default).

    Returns:
        The populated registry; plugin exceptions are recorded in ``errors``.
    """
    registry = registry or PluginRegistry()
    try:
        discovered = entry_points()
        if hasattr(discovered, "select"):
            selected = discovered.select(group="okfoo.plugins")
        elif isinstance(discovered, dict):
            selected = discovered.get("okfoo.plugins", [])
        else:
            selected = discovered
    except Exception as exc:  # noqa: BLE001 - plugin discovery must not crash
        registry.errors.append(f"entry point discovery failed: {exc}")
        return registry

    for entry_point in selected:
        try:
            loaded = entry_point.load()
            plugin = loaded() if isinstance(loaded, type) else loaded
            if hasattr(plugin, "register"):
                plugin.register(registry)
            elif callable(plugin):
                plugin(registry)
            else:
                registry.errors.append(
                    f"{entry_point.name}: entry point is not a plugin"
                )
        except Exception as exc:  # noqa: BLE001 - isolate plugin failures
            registry.errors.append(f"{entry_point.name}: {exc}")
    return registry


@beartype
def get_registry() -> PluginRegistry:
    """Return the process-wide registry, loading plugins once."""
    global _REGISTRY
    if _REGISTRY is None:
        _REGISTRY = load_plugins()
    return _REGISTRY


@beartype
def reset_plugins(registry: PluginRegistry | None = None) -> PluginRegistry:
    """Replace the process-wide registry (primarily for tests)."""
    global _REGISTRY
    _REGISTRY = registry or PluginRegistry()
    return _REGISTRY


__all__ = [
    "EMBEDDER_FACTORY",
    "PLUGIN_API_VERSION",
    "IMPORTER",
    "MCP_HANDLER",
    "Plugin",
    "PluginRegistry",
    "PluginTool",
    "get_registry",
    "load_plugins",
    "reset_plugins",
]
```
