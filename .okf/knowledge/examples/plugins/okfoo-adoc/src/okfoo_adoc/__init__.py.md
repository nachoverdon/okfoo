---
type: Source
title: __init__.py
description: Source file examples/plugins/okfoo-adoc/src/okfoo_adoc/__init__.py (python).
resource: /examples/plugins/okfoo-adoc/src/okfoo_adoc/__init__.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T10:41:19+00:00'
sources:
- id: source
  resource: /examples/plugins/okfoo-adoc/src/okfoo_adoc/__init__.py
  title: examples/plugins/okfoo-adoc/src/okfoo_adoc/__init__.py
  last_modified: '2026-12-10T10:41:19+00:00'
x-okfoo-source-hash: a61f134c6feacc58848d23c33eccee07a860894482da6989433cd3a2cb7bdd3f
---

# Overview

Auto-generated concept for `examples/plugins/okfoo-adoc/src/okfoo_adoc/__init__.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `examples/plugins/okfoo-adoc/src/okfoo_adoc/__init__.py` |
| Bytes | 1270 |
| Lines | 42 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `convert_adoc` | 14 |
| class | `AdocPlugin` | 32 |
| method | `AdocPlugin.register` | 37 |

## API Documentation

````text
[module] __init__

Example okfoo plugin: AsciiDoc import + an 8-dimension hashing embedder.

[function] convert_adoc

Convert basic AsciiDoc headings to Markdown; keep the body text.

[class] AdocPlugin

Plugin entry point loaded from the ``okfoo.plugins`` group.
````

## Content

Excerpt of `examples/plugins/okfoo-adoc/src/okfoo_adoc/__init__.py` (captured at generation).

```python
"""Example okfoo plugin: AsciiDoc import + an 8-dimension hashing embedder."""

from __future__ import annotations

import re
from pathlib import Path

from okfoo.embeddings import HashingEmbedder
from okfoo.plugins import PluginRegistry

_HEADING = re.compile(r"^(=+)\s+(.*\S)\s*$")


def convert_adoc(path: Path) -> tuple[str, str, list[str]]:
    """Convert basic AsciiDoc headings to Markdown; keep the body text."""
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    output: list[str] = []
    title: str | None = None
    for line in lines:
        match = _HEADING.match(line)
        if match:
            level = min(len(match.group(1)), 6)
            text = match.group(2)
            if title is None:
                title = text
            output.append("#" * level + " " + text)
        else:
            output.append(line)
    return "\n".join(output).strip(), title or path.stem, []


class AdocPlugin:
    """Plugin entry point loaded from the ``okfoo.plugins`` group."""

    name = "okfoo-adoc"

    def register(self, registry: PluginRegistry) -> None:
        registry.register_importer(".adoc", convert_adoc)
        registry.register_embedder("hash-8", lambda: HashingEmbedder("hash-8", 8))


plugin = AdocPlugin()
```
