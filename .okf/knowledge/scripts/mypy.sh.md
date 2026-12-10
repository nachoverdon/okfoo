---
type: Script
title: mypy.sh
description: Script file scripts/mypy.sh (shell).
resource: /scripts/mypy.sh
tags:
- shell
- script
generated:
  by: okfoo/scanner
  at: '2026-12-10T09:03:54+00:00'
sources:
- id: source
  resource: /scripts/mypy.sh
  title: scripts/mypy.sh
  last_modified: '2026-12-10T09:03:54+00:00'
x-okfoo-source-hash: aada837a9e4017ea0fb6102256da239fe2ebde8b356ca91720ed60bab93940fc
---

# Overview

Auto-generated concept for `scripts/mypy.sh`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Script |
| Language | shell |
| Path | `scripts/mypy.sh` |
| Bytes | 199 |
| Lines | 10 |

## Content

Excerpt of `scripts/mypy.sh` (captured at generation).

```shell
#!/usr/bin/env bash
# Run mypy with the project virtualenv when available.
set -euo pipefail

PYTHON=python3
if [ -x .venv/bin/python ]; then
  PYTHON=.venv/bin/python
fi

exec "$PYTHON" -m mypy src
```
