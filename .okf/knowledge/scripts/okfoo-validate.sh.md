---
type: Script
title: okfoo-validate.sh
description: Script file scripts/okfoo-validate.sh (shell).
resource: /scripts/okfoo-validate.sh
tags:
- shell
- script
generated:
  by: okfoo/scanner
  at: '2026-12-10T09:03:54+00:00'
sources:
- id: source
  resource: /scripts/okfoo-validate.sh
  title: scripts/okfoo-validate.sh
  last_modified: '2026-12-10T09:03:54+00:00'
x-okfoo-source-hash: 99663367ebf51fa155db3fb2715e50023499ee93e78e8b2aa352ed37cc131402
---

# Overview

Auto-generated concept for `scripts/okfoo-validate.sh`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Script |
| Language | shell |
| Path | `scripts/okfoo-validate.sh` |
| Bytes | 307 |
| Lines | 11 |

## Content

Excerpt of `scripts/okfoo-validate.sh` (captured at generation).

```shell
#!/usr/bin/env bash
# Validate this repository's own OKF bundle. Used by pre-commit and CI.
set -euo pipefail

PYTHON=python3
if [ -x .venv/bin/python ]; then
  PYTHON=.venv/bin/python
fi

export PYTHONPATH="${PYTHONPATH:+$PYTHONPATH:}src"
exec "$PYTHON" -m okfoo validate --strict --manifest okf-base.yaml
```
