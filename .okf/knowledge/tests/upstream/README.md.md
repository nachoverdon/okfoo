---
type: Document
title: README.md
description: Document file tests/upstream/README.md (markdown).
resource: /tests/upstream/README.md
tags:
- markdown
- document
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /tests/upstream/README.md
  title: tests/upstream/README.md
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: a65f9d86c2f9b071ffce792d8d5f86ef3db7ffc511e5cb1e7cbf93ccd50a247a
okf_id: okf_0eaa24b400586be9aee8056c7e46d051
---

# Overview

Auto-generated concept for `tests/upstream/README.md`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Document |
| Language | markdown |
| Path | `tests/upstream/README.md` |
| Bytes | 640 |
| Lines | 17 |

## Content

Excerpt of `tests/upstream/README.md` (captured at generation).

```markdown
# Upstream test suite (adapted from okflint)

These tests are adapted from [`okflint`](https://github.com/mattdav/okflint)
(MIT, fork `bramtenhove/okflint` branch `feat/okf-0.3`). Only the package name
was changed (`okflint` → `okfoo`); the fixtures and assertions are otherwise
upstream.

They are vendored to pin the v0.3 validator, scanner, manifest, audit, cohesion,
index and vault semantics against the original test suite. `test_cli.py` was
omitted because `okfoo` ships a different unified CLI; CLI behavior is covered
by `tests/test_cli.py` and `tests/test_agent_dashboard.py`.

Run them with:

```bash
pytest tests/upstream
```
```
