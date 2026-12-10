---
type: Script
title: pytest.sh
description: Script file scripts/pytest.sh (shell).
resource: /scripts/pytest.sh
tags:
- shell
- script
generated:
  by: okfoo/scanner
  at: '2026-12-10T09:03:54+00:00'
sources:
- id: source
  resource: /scripts/pytest.sh
  title: scripts/pytest.sh
  last_modified: '2026-12-10T09:03:54+00:00'
x-okfoo-source-hash: 18e14d79fc89fc6b7b57aeab5cf42e3cc5cae977a772f79db4a44e47f842e742
---

# Overview

Auto-generated concept for `scripts/pytest.sh`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Script |
| Language | shell |
| Path | `scripts/pytest.sh` |
| Bytes | 276 |
| Lines | 11 |

## Content

Excerpt of `scripts/pytest.sh` (captured at generation).

```shell
#!/usr/bin/env bash
# Run the test suite with the project virtualenv when available.
set -euo pipefail

PYTHON=python3
if [ -x .venv/bin/python ]; then
  PYTHON=.venv/bin/python
fi

export PYTHONPATH="${PYTHONPATH:+$PYTHONPATH:}src"
exec "$PYTHON" -m pytest -q -p no:warnings
```
