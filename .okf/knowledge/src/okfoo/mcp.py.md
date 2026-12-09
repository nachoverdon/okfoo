---
type: Source
title: mcp.py
description: Source file src/okfoo/mcp.py (python).
resource: /src/okfoo/mcp.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /src/okfoo/mcp.py
  title: src/okfoo/mcp.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: d06883a61fd8407ef0294766fb118c810314f51ea8f446bdb3207e9d5cb51638
okf_id: okf_31e741b0ec46b1b710b57f12c9c5c94f
---

# Overview

Auto-generated concept for `src/okfoo/mcp.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/mcp.py` |
| Bytes | 14200 |
| Lines | 465 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `Tool` | 54 |
| function | `_json_ready` | 160 |
| function | `_tool_status` | 171 |
| function | `_tool_search` | 181 |
| function | `_tool_context` | 202 |
| function | `_tool_manifest` | 224 |
| function | `_tool_validate` | 251 |
| function | `_tool_note` | 269 |
| function | `_tool_feedback` | 287 |
| function | `_tool_log` | 305 |
| function | `handle_request` | 332 |
| function | `serve` | 430 |

## Content

Excerpt of `src/okfoo/mcp.py` (captured at generation).

```python
"""Minimal Model Context Protocol server for an OKF bundle.

A dependency-free stdio JSON-RPC server exposing the tools an agent needs to
consume a bundle (status, search, context, manifest, validate) plus explicit,
bounded durable-capture tools (note, feedback, log).

Messages are newline-delimited JSON-RPC 2.0, matching the MCP stdio transport.
Capture writes never accept a caller-supplied path, require an idempotency key,
and are size-limited (see :mod:`okfoo.capture`).
"""

from __future__ import annotations

import json
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from beartype import beartype

from okfoo.capture import append_log, capture_feedback, capture_note
from okfoo.parser import load_bundle
from okfoo.search import search as search_concepts
from okfoo.validate import run_validate

SERVER_NAME = "okfoo"
SERVER_VERSION = "0.1.0"
PROTOCOL_VERSION = "2024-11-05"
SKILL_URI = "skill://okfoo/SKILL.md"

SKILL_MARKDOWN = """\
# okfoo agent skill

Use the okfoo MCP server to consult this repository's OKF v0.3 bundle.

1. Call `okfoo_status` to confirm the bundle exists and see its size.
2. Call `okfoo_search` before answering questions about the project.
3. Call `okfoo_context` to read a concept in full by stable ID or path.
4. Cite the concept paths returned by the tools.
5. Call `okfoo_validate` before proposing knowledge changes.
6. Prefer `okfoo_manifest` for cheap metadata scans (`summary`/`hit` modes).
7. Capture durable knowledge with `okfoo_note`, `okfoo_feedback` or
   `okfoo_log`, always with a stable `idempotency_key`.
8. Propose, never self-approve: capture writes start as `proposed` memory;
   approval is a human decision (`okfoo memory review`).

Writes are bounded: no caller-supplied paths, 64 KiB bodies, sanitised slugs.
"""


@dataclass(frozen=True)
class Tool:
    """An MCP tool definition."""

    name: str
    description: str
    input_schema: dict[str, Any]


TOOLS: tuple[Tool, ...] = (
    Tool(
        name="okfoo_status",
        description="Return bundle status: concept count and file paths.",
        input_schema={
            "type": "object",
            "properties": {},
            "additionalProperties": False,
        },
    ),
    Tool(
        name="okfoo_search",
        description="Search concepts with BM25 (optionally semantics).",
        input_schema={
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "top_k": {"type": "integer", "minimum": 1, "maximum": 50},
                "semantic": {"type": "boolean"},
            },
            "required": ["query"],
        },
    ),
    Tool(
        name="okfoo_context",
        description="Read full bodies of concepts by stable ID or relative path.",
        input_schema={
            "type": "object",
            "properties": {
                "refs": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["refs"],
        },
    ),
    Tool(
        name="okfoo_manifest",
        description="List concept metadata without reading bodies.",
        input_schema={
            "type": "object",
            "properties": {
                "limit": {"type": "integer", "minimum": 1, "maximum": 500},
                "offset": {"type": "integer", "minimum": 0},
            },
        },
    ),
    Tool(
        name="okfoo_validate",
        description="Validate the bundle against an OKF manifest.",
        input_schema={
            "type": "object",
            "properties": {"manifest": {"type": "string"}},
            "required": ["manifest"],
        },
    ),
    Tool(
        name="okfoo_note",
        description="Capture a durable note (proposed memory). Idempotent.",
        input_schema={
            "type": "object",
```
