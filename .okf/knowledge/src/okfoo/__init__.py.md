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
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /src/okfoo/__init__.py
  title: src/okfoo/__init__.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: 5e2773a1def48960783158c64fdd0191b39b2b216a90afc658dc567766885259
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
__version__ = "0.1.0"
__okf_version__ = "0.3"

__all__ = ["__okf_version__", "__version__"]
```
