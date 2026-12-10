---
type: Document
title: PLUGINS.md
description: Document file docs/PLUGINS.md (markdown).
resource: /docs/PLUGINS.md
tags:
- markdown
- document
generated:
  by: okfoo/scanner
  at: '2026-12-10T10:41:19+00:00'
sources:
- id: source
  resource: /docs/PLUGINS.md
  title: docs/PLUGINS.md
  last_modified: '2026-12-10T10:41:19+00:00'
x-okfoo-source-hash: 81ef2ee3fcfaf8da6d254e3ddc8dbc11757fac59d8085cf785d4d1c78bd7bf01
---

# Overview

Auto-generated concept for `docs/PLUGINS.md`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Document |
| Language | markdown |
| Path | `docs/PLUGINS.md` |
| Bytes | 2484 |
| Lines | 92 |

## Content

Excerpt of `docs/PLUGINS.md` (captured at generation).

```markdown
# Plugins

okfoo can be extended without patching the core. A plugin is a Python package
that declares an entry point in the `okfoo.plugins` group and registers one or
more capabilities.

Plugin API version: **1**.

## Entry point

```toml
[project.entry-points."okfoo.plugins"]
adoc = "okfoo_adoc:plugin"
```

The entry point resolves to either:

- an object with a `register(registry)` method, or
- a class/callable that takes the registry.

Plugins are loaded lazily on first use. A failing plugin is isolated and
recorded; `okfoo doctor` reports it (see `PluginRegistry.errors`).

## Registry API

```python
from okfoo.plugins import PluginRegistry


class MyPlugin:
    name = "my-plugin"

    def register(self, registry: PluginRegistry) -> None:
        registry.register_importer(".adoc", convert_adoc)
        registry.register_embedder("my-embedder", make_embedder)
        registry.register_mcp_tool(
            "my_tool",
            "What the tool does.",
            {"type": "object", "properties": {}},
            handle_my_tool,
        )
```

### Importer

```python
def convert_adoc(path: Path) -> tuple[str, str, list[str]]:
    return markdown, title, warnings
```

Extensions are matched case-insensitively. Built-in converters take
precedence.

### Embedder

```python
def make_embedder() -> Embedder:
    return HashingEmbedder("my-embedder", 256)
```

Plugin embedders are available through `okfoo vector index --embedder
my-embedder`, search and eval.

### MCP tool

```python
def handle_my_tool(bundle: Path, args: dict) -> dict:
    return {"result": ...}
```

Plugin tools appear in legacy and modern `tools/list` and are callable through
`tools/call`. Keep handlers deterministic and bounded like the built-ins.

## Example

[`examples/plugins/okfoo-adoc`](https://github.com/nachoverdon/okfoo/tree/master/examples/plugins/okfoo-adoc)
registers an AsciiDoc importer and an 8-dimension hashing embedder:

```bash
pip install -e examples/plugins/okfoo-adoc
okfoo add chapter.adoc
okfoo vector index --embedder hash-8
```

## Stability and safety

- The API is versioned; breaking changes require a new plugin API version.
- Plugins run in-process and have normal Python permissions. Install only
  plugins you trust.
- Plugin errors are isolated from the core, but a plugin can still break its
  own importers/embedders/tools.
- Keep plugin-generated concepts deterministic and mark generated files with
  `generated.by: <plugin>` if you add a generator.
```
