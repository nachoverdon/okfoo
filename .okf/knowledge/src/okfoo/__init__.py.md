---
type: Source
title: __init__.py
description: Source file src/okfoo/__init__.py (python).
resource: /src/okfoo/__init__.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T11:55:20+00:00'
sources:
- id: source
  resource: /src/okfoo/__init__.py
  title: src/okfoo/__init__.py
  last_modified: '2026-12-10T11:55:20+00:00'
x-okfoo-source-hash: 6cda36732cb3213b4d301e88d2d46ac7c686c482a94c87cf49516c8284ccc2e5
okf_id: okf_a35f10e975d9d0c37e635886d34cacbb
---

# Overview

Auto-generated concept for `src/okfoo/__init__.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/__init__.py` |
| Bytes | 469 |
| Lines | 17 |

## API Documentation

````text
[module] __init__

okfoo — OKF v0.3 knowledge base generator, validator and search.

Merges two upstream projects:

* ``superops-team/okf`` (Apache-2.0) — generation, search, MCP, memory.
* ``okflint`` (MIT, bramtenhove fork of mattdav) — v0.3 validator, audit, index.

See ``ATTRIBUTION.md`` for the detailed lineage.
````

## Content

Excerpt of `src/okfoo/__init__.py` (captured at generation).

```python
"""okfoo — OKF v0.3 knowledge base generator, validator and search.

Merges two upstream projects:

* ``superops-team/okf`` (Apache-2.0) — generation, search, MCP, memory.
* ``okflint`` (MIT, bramtenhove fork of mattdav) — v0.3 validator, audit, index.

See ``ATTRIBUTION.md`` for the detailed lineage.
"""

from __future__ import annotations

__project_name__ = "okfoo"
__version__ = "0.5.0"
__okf_version__ = "0.3"

__all__ = ["__okf_version__", "__version__"]
```
