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
  at: '2026-12-10T08:14:08+00:00'
sources:
- id: source
  resource: /src/okfoo/mcp.py
  title: src/okfoo/mcp.py
  last_modified: '2026-12-10T08:14:08+00:00'
x-okfoo-source-hash: e9c74143b79b8cb8655b3fae56f54954f0a4b68405a4ff0eb84c7a90a20978f2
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
| Bytes | 26482 |
| Lines | 814 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `ServerState` | 66 |
| class | `Tool` | 93 |
| class | `Prompt` | 102 |
| function | `_json_ready` | 227 |
| function | `_tool_status` | 238 |
| function | `_tool_search` | 248 |
| function | `_tool_context` | 275 |
| function | `_tool_manifest` | 297 |
| function | `_tool_validate` | 324 |
| function | `_tool_note` | 342 |
| function | `_tool_feedback` | 360 |
| function | `_tool_log` | 378 |
| function | `_skill_resource` | 405 |
| function | `_skill_descriptor` | 415 |
| function | `_modern_result` | 431 |
| function | `_has_modern_meta` | 449 |
| function | `_has_skills_capability` | 454 |
| function | `handle_request` | 463 |
| function | `serve` | 764 |

## API Documentation

````text
[module] mcp

Model Context Protocol server for an OKF bundle.

A dependency-free stdio JSON-RPC server exposing the tools an agent needs to
consume a bundle (status, search, context, manifest, validate) plus explicit,
bounded durable-capture tools (note, feedback, log).

Supports dual protocol eras:

* **legacy ``2024-11-05``** — ``initialize`` then ``tools/*``, ``resources/*``,
  ``prompts/*`` and ``ping``.
* **modern ``2026-07-28``** — stateless requests carrying a per-request
  ``_meta`` object, ``server/discover``, a modern tool subset, the static
  Skill resource, and ``skills/list`` / ``skills/get`` behind the Skills
  extension capability.

Messages are newline-delimited JSON-RPC 2.0, matching the MCP stdio transport.
Capture writes never accept a caller-supplied path, require an idempotency key,
and are size-limited (see :mod:`okfoo.capture`).

[class] ServerState

Per-process era selection for dual-era MCP.

[class] Tool

An MCP tool definition.

[class] Prompt

An MCP prompt definition.

[function] handle_request

Handle one JSON-RPC request, returning a response or None for notifications.

Args:
    bundle: Bundle root exposed to the agent.
    request: Parsed JSON-RPC request.
    state: Optional process-lifetime era state. When omitted, each request
        is handled independently (legacy unless modern ``_meta`` is
        present), which keeps direct library calls convenient. ``serve``
        passes a shared state and enforces strict era selection.

Returns:
    A JSON-RPC response, or None for notifications.

[function] serve

Serve MCP over stdio until EOF.

The first request selects the era: a modern request carrying ``_meta``
selects ``2026-07-28``; ``initialize`` selects legacy ``2024-11-05``.

Args:
    bundle: Bundle root exposed to the agent.
````

## Content

Excerpt of `src/okfoo/mcp.py` (captured at generation).

```python
"""Model Context Protocol server for an OKF bundle.

A dependency-free stdio JSON-RPC server exposing the tools an agent needs to
consume a bundle (status, search, context, manifest, validate) plus explicit,
bounded durable-capture tools (note, feedback, log).

Supports dual protocol eras:

* **legacy ``2024-11-05``** — ``initialize`` then ``tools/*``, ``resources/*``,
  ``prompts/*`` and ``ping``.
* **modern ``2026-07-28``** — stateless requests carrying a per-request
  ``_meta`` object, ``server/discover``, a modern tool subset, the static
  Skill resource, and ``skills/list`` / ``skills/get`` behind the Skills
  extension capability.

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
from typing import Any, Literal

from beartype import beartype

from okfoo import __version__
from okfoo.capture import append_log, capture_feedback, capture_note
from okfoo.parser import load_bundle
from okfoo.search import search as search_concepts
from okfoo.validate import run_validate

SERVER_NAME = "okfoo"
SERVER_VERSION = __version__
LEGACY_PROTOCOL_VERSION = "2024-11-05"
MODERN_PROTOCOL_VERSION = "2026-07-28"
#: Backwards-compatible alias for the legacy version.
PROTOCOL_VERSION = LEGACY_PROTOCOL_VERSION
SKILL_URI = "skill://okfoo/SKILL.md"
SKILLS_EXTENSION_ID = "io.modelcontextprotocol/skills"
UNSUPPORTED_PROTOCOL_VERSION_CODE = -32022
MISSING_CLIENT_CAPABILITY_CODE = -32021
MODERN_ONLY_METHODS: frozenset[str] = frozenset(
    {"server/discover", "skills/list", "skills/get"}
)
MODERN_TOOL_NAMES: frozenset[str] = frozenset(
    {
        "okfoo_context",
        "okfoo_feedback",
        "okfoo_log",
        "okfoo_manifest",
        "okfoo_note",
        "okfoo_search",
        "okfoo_status",
        "okfoo_validate",
    }
)


@dataclass
class ServerState:
    """Per-process era selection for dual-era MCP."""

    era: Literal["legacy", "modern"] | None = None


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


@dataclass(frozen=True)
class Prompt:
    """An MCP prompt definition."""

    name: str
    description: str
    arguments: tuple[dict[str, Any], ...] = ()


PROMPTS: tuple[Prompt, ...] = (
    Prompt(
        name="okfoo-query",
        description="Answer a question from the OKF bundle using okfoo tools.",
        arguments=(
            {
                "name": "question",
                "description": "The question to answer.",
                "required": True,
            },
        ),
    ),
    Prompt(
        name="okfoo-workflow",
        description="Run the standard okfoo agent workflow for this bundle.",
    ),
)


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
            "properties": {
                "title": {"type": "string"},
                "body": {"type": "string"},
                "idempotency_key": {"type": "string"},
                "tags": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["title", "body", "idempotency_key"],
        },
    ),
    Tool(
        name="okfoo_feedback",
        description="Capture user feedback as a concept. Idempotent.",
        input_schema={
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "body": {"type": "string"},
                "idempotency_key": {"type": "string"},
                "tags": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["title", "body", "idempotency_key"],
        },
    ),
    Tool(
        name="okfoo_log",
        description="Append a dated entry to log.md. Optionally idempotent.",
        input_schema={
            "type": "object",
            "properties": {
                "entry": {"type": "string"},
                "idempotency_key": {"type": "string"},
            },
            "required": ["entry"],
        },
    ),
)


@beartype
def _json_ready(value: Any) -> Any:
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, dict):
        return {str(k): _json_ready(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_ready(v) for v in value]
    return value


@beartype
def _tool_status(bundle: Path, _args: dict[str, Any]) -> dict[str, Any]:
    concepts = load_bundle(bundle)
    return {
        "bundle": str(bundle),
        "concepts": len(concepts),
        "paths": [c.concept_id for c in concepts if c.concept_id],
    }


@beartype
def _tool_search(bundle: Path, args: dict[str, Any]) -> dict[str, Any]:
    query = str(args.get("query", ""))
    top_k = int(args.get("top_k", 10))
    semantic = bool(args.get("semantic", False))
    hits = search_concepts(
        load_bundle(bundle),
        query,
        top_k=top_k,
        semantic=semantic,
        cache_path=bundle / ".okfoo" / "bm25.json",
    )
    return {
        "query": query,
        "hits": [
            {
                "path": hit.path,
                "title": hit.title,
                "score": hit.score,
                "channel": hit.channel,
                "snippet": hit.snippet,
            }
            for hit in hits
        ],
    }


@beartype
def _tool_context(bundle: Path, args: dict[str, Any]) -> dict[str, Any]:
    refs = args.get("refs", [])
    if not isinstance(refs, list):
        refs = [refs]
    wanted = {str(ref) for ref in refs}
    concepts = []
    for concept in load_bundle(bundle):
        identifiers = {concept.okf_id, concept.concept_id, str(concept.path)}
        if identifiers & wanted:
            concepts.append(
                {
                    "id": concept.okf_id,
                    "concept_id": concept.concept_id,
                    "type": concept.type,
                    "title": concept.title,
                    "body": concept.body,
                }
            )
    return {"concepts": concepts}


@beartype
def _tool_manifest(bundle: Path, args: dict[str, Any]) -> dict[str, Any]:
    limit = min(int(args.get("limit", 100)), 500)
    offset = max(int(args.get("offset", 0)), 0)
    concepts = sorted(load_bundle(bundle), key=lambda c: c.concept_id or "")
    window = concepts[offset : offset + limit]
    return {
        "total": len(concepts),
        "offset": offset,
        "limit": limit,
        "items": [
            {
                "id": c.okf_id,
                "path": c.concept_id,
                "type": c.type,
                "title": c.title,
                "description": c.description,
                "tags": list(c.tags),
                "status": c.status,
                "trust": c.trust_tier().value,
                "stale": c.is_stale,
            }
            for c in window
        ],
    }


@beartype
def _tool_validate(bundle: Path, args: dict[str, Any]) -> dict[str, Any]:
    manifest = Path(str(args.get("manifest", "okf-base.yaml")))
    errors, code = run_validate(manifest, [bundle])
    return {
        "exit_code": code,
        "diagnostics": [
            {
                "code": e.code,
                "file": e.file,
                "severity": e.severity,
                "message": e.message,
            }
            for e in errors
        ],
    }


@beartype
def _tool_note(bundle: Path, args: dict[str, Any]) -> dict[str, Any]:
    tags = args.get("tags", [])
    result = capture_note(
        bundle,
        title=str(args.get("title", "")),
        body=str(args.get("body", "")),
        idempotency_key=str(args.get("idempotency_key", "")),
        tags=tags if isinstance(tags, list) else [],
    )
    return {
        "path": result.path,
        "created": result.created,
        "tool": result.tool,
        "idempotency_key": result.idempotency_key,
    }


@beartype
def _tool_feedback(bundle: Path, args: dict[str, Any]) -> dict[str, Any]:
    tags = args.get("tags", [])
    result = capture_feedback(
        bundle,
        title=str(args.get("title", "")),
        body=str(args.get("body", "")),
        idempotency_key=str(args.get("idempotency_key", "")),
        tags=tags if isinstance(tags, list) else [],
    )
    return {
        "path": result.path,
        "created": result.created,
        "tool": result.tool,
        "idempotency_key": result.idempotency_key,
    }


@beartype
def _tool_log(bundle: Path, args: dict[str, Any]) -> dict[str, Any]:
    key = args.get("idempotency_key")
    result = append_log(
        bundle,
        entry=str(args.get("entry", "")),
        idempotency_key=str(key) if key else None,
    )
    return {
        "path": result.path,
        "created": result.created,
        "tool": result.tool,
    }


_HANDLERS: dict[str, Callable[[Path, dict[str, Any]], dict[str, Any]]] = {
    "okfoo_status": _tool_status,
    "okfoo_search": _tool_search,
    "okfoo_context": _tool_context,
    "okfoo_manifest": _tool_manifest,
    "okfoo_validate": _tool_validate,
    "okfoo_note": _tool_note,
    "okfoo_feedback": _tool_feedback,
    "okfoo_log": _tool_log,
}


@beartype
def _skill_resource() -> dict[str, Any]:
    return {
        "uri": SKILL_URI,
        "name": "okfoo skill",
        "description": "Agent workflow for consuming an OKF bundle.",
        "mimeType": "text/markdown",
    }


@beartype
def _skill_descriptor() -> dict[str, Any]:
    return {
        "uri": SKILL_URI,
        "name": "okfoo",
        "description": "Agent workflow for consuming an OKF bundle.",
        "resources": [
            {
                "uri": SKILL_URI,
                "name": "okfoo skill",
                "mimeType": "text/markdown",
            }
        ],
    }


@beartype
def _modern_result(data: dict[str, Any], *, cacheable: bool) -> dict[str, Any]:
    result: dict[str, Any] = {
        "resultType": "complete",
        "_meta": {
            "io.modelcontextprotocol/serverInfo": {
                "name": SERVER_NAME,
                "version": SERVER_VERSION,
            }
        },
    }
    if cacheable:
        result["ttlMs"] = 300000
        result["cacheScope"] = "private"
    result.update(data)
    return result


@beartype
def _has_modern_meta(params: Any) -> bool:
    return isinstance(params, dict) and "_meta" in params


@beartype
def _has_skills_capability(meta: dict[str, Any]) -> bool:
    capabilities = meta.get("io.modelcontextprotocol/clientCapabilities")
    if not isinstance(capabilities, dict):
        return False
    extensions = capabilities.get("extensions")
    return isinstance(extensions, dict) and SKILLS_EXTENSION_ID in extensions


@beartype
def handle_request(
    bundle: Path,
    request: dict[str, Any],
    *,
    state: ServerState | None = None,
) -> dict[str, Any] | None:
    """Handle one JSON-RPC request, returning a response or None for notifications.

    Args:
        bundle: Bundle root exposed to the agent.
        request: Parsed JSON-RPC request.
        state: Optional process-lifetime era state. When omitted, each request
            is handled independently (legacy unless modern ``_meta`` is
            present), which keeps direct library calls convenient. ``serve``
            passes a shared state and enforces strict era selection.

    Returns:
        A JSON-RPC response, or None for notifications.
    """
    provided_state = state is not None
    if state is None:
        state = ServerState()
    method = request.get("method")
    method_name = str(method)
    request_id = request.get("id")
    params = request.get("params") or {}
    if not isinstance(params, dict):
        params = {}

    if request_id is None and method_name.startswith("notifications/"):
        return None

    def ok(result: Any) -> dict[str, Any]:
        return {"jsonrpc": "2.0", "id": request_id, "result": _json_ready(result)}

    def error(code: int, message: str) -> dict[str, Any]:
        return {
            "jsonrpc": "2.0",
```
