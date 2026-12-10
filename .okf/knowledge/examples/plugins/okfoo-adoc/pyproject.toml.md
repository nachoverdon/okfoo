---
type: Configuration
title: pyproject.toml
description: Configuration file examples/plugins/okfoo-adoc/pyproject.toml (toml).
resource: /examples/plugins/okfoo-adoc/pyproject.toml
tags:
- toml
- configuration
generated:
  by: okfoo/scanner
  at: '2026-12-10T10:41:19+00:00'
sources:
- id: source
  resource: /examples/plugins/okfoo-adoc/pyproject.toml
  title: examples/plugins/okfoo-adoc/pyproject.toml
  last_modified: '2026-12-10T10:41:19+00:00'
x-okfoo-source-hash: 3c5c124954b5b9507740a83a74b279f3102e0f60ed56ccfc04860645acff781d
---

# Overview

Auto-generated concept for `examples/plugins/okfoo-adoc/pyproject.toml`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Configuration |
| Language | toml |
| Path | `examples/plugins/okfoo-adoc/pyproject.toml` |
| Bytes | 383 |
| Lines | 16 |

## Content

Excerpt of `examples/plugins/okfoo-adoc/pyproject.toml` (captured at generation).

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "okfoo-adoc"
version = "0.1.0"
description = "Example okfoo plugin: AsciiDoc importer and a tiny embedder."
requires-python = ">=3.12"
dependencies = ["okfoo"]

[project.entry-points."okfoo.plugins"]
adoc = "okfoo_adoc:plugin"

[tool.hatch.build.targets.wheel]
packages = ["src/okfoo_adoc"]
```
