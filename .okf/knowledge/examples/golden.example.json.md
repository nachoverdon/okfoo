---
type: Configuration
title: golden.example.json
description: Configuration file examples/golden.example.json (json).
resource: /examples/golden.example.json
tags:
- json
- configuration
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /examples/golden.example.json
  title: examples/golden.example.json
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: 76909551ac1951b9b4d0a01e3d45666569c1c3714fd76a4ccfafd874d0afc3a0
okf_id: okf_c8143de0fdf4ec00cc557421a6630638
---

# Overview

Auto-generated concept for `examples/golden.example.json`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Configuration |
| Language | json |
| Path | `examples/golden.example.json` |
| Bytes | 438 |
| Lines | 18 |

## Content

Excerpt of `examples/golden.example.json` (captured at generation).

```json
{
  "description": "Example golden query set. expected_docs match concept paths, file names or stems relative to the bundle.",
  "k": 5,
  "cases": [
    {
      "query": "how do I rebuild the vector index",
      "expected_docs": ["vector", "vector.json"]
    },
    {
      "query": "retry logic",
      "expected_docs": ["app.py"]
    },
    {
      "query": "caching and invalidation",
      "expected_docs": ["NOTES.md"]
    }
  ]
}
```
