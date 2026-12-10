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
from okfoo.plugins import get_registry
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
BundleInput = Path | dict[str, Path]
UNSUPPORTED_PROTOCOL_VERSION_CODE = -32022
MISSING_CLIENT_CAPABILITY_CODE = -32021
MODERN_ONLY_METHODS: frozenset[str] = frozenset(
    {"server/discover", "skills/list", "skills/get"}
)
#: Built-in modern tools; plugin tools are added dynamically by
#: :func:`_tool_definitions`.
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
---
name: okfoo
description: >-
  Agent workflow for consuming an OKF v0.3 knowledge bundle with okfoo.
---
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
def _tool_definitions() -> tuple[Tool, ...]:
    plugin_tools = tuple(
        Tool(
            name=tool.name,
            description=tool.description,
            input_schema=tool.input_schema,
        )
        for tool in get_registry().tools.values()
    )
    return TOOLS + plugin_tools


@beartype
def _tool_handlers() -> dict[str, Callable[[Path, dict[str, Any]], dict[str, Any]]]:
    handlers = dict(_HANDLERS)
    for name, tool in get_registry().tools.items():
        handlers[name] = tool.handler
    return handlers


@beartype
def _bundle_map(bundle: BundleInput) -> dict[str, Path]:
    if isinstance(bundle, dict):
        return bundle
    return {bundle.name or "default": bundle}


@beartype
def _select_bundle(bundle: BundleInput, arguments: Any) -> Path:
    bundles = _bundle_map(bundle)
    if not bundles:
        raise ValueError("no bundles configured")
    if not isinstance(arguments, dict):
        return next(iter(bundles.values()))
    name = arguments.get("bundle")
    if name is None:
        return next(iter(bundles.values()))
    if str(name) not in bundles:
        available = ", ".join(sorted(bundles))
        raise ValueError(f"unknown bundle {name!r}; available: {available}")
    return bundles[str(name)]


@beartype
def _tool_dict(tool: Tool) -> dict[str, Any]:
    schema = dict(tool.input_schema)
    properties = dict(schema.get("properties", {}))
    properties.setdefault(
        "bundle",
        {
            "type": "string",
            "description": "Bundle name for multi-bundle servers.",
        },
    )
    schema["properties"] = properties
    return {
        "name": tool.name,
        "description": tool.description,
        "inputSchema": schema,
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
    bundle: BundleInput,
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
            "id": request_id,
            "error": {"code": code, "message": message},
        }

    def error_with_data(code: int, message: str, data: Any) -> dict[str, Any]:
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {"code": code, "message": message, "data": data},
        }

    def call_tool(tool_name: Any, arguments: Any) -> tuple[list[dict[str, Any]], bool]:
        handler = _tool_handlers().get(str(tool_name))
        if handler is None:
            return [{"type": "text", "text": f"unknown tool: {tool_name}"}], True
        try:
            selected = _select_bundle(bundle, arguments)
            result = handler(selected, arguments if isinstance(arguments, dict) else {})
        except Exception as exc:  # noqa: BLE001 - surface as tool error
            return [{"type": "text", "text": str(exc)}], True
        return [
            {
                "type": "text",
                "text": json.dumps(_json_ready(result), indent=2, ensure_ascii=False),
            }
        ], False

    def parse_modern_meta() -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
        meta = params.get("_meta")
        if not isinstance(meta, dict):
            return None, error(-32602, "missing modern request _meta")
        version = meta.get("io.modelcontextprotocol/protocolVersion")
        if not isinstance(version, str) or not version:
            return None, error(
                -32602, "missing io.modelcontextprotocol/protocolVersion"
            )
        capabilities = meta.get("io.modelcontextprotocol/clientCapabilities")
        if not isinstance(capabilities, dict):
            return None, error(
                -32602, "missing io.modelcontextprotocol/clientCapabilities"
            )
        if version != MODERN_PROTOCOL_VERSION:
            return None, error_with_data(
                UNSUPPORTED_PROTOCOL_VERSION_CODE,
                "unsupported protocol version",
                {
                    "supported": [MODERN_PROTOCOL_VERSION],
                    "requested": version,
                },
            )
        return meta, None

    # ---- Era selection ---------------------------------------------------
    if state.era is None:
        if _has_modern_meta(params):
            state.era = "modern"
        elif method_name == "initialize" or not provided_state:
            state.era = "legacy"
        else:
            return error(
                -32600,
                "request must begin with initialize (legacy) or carry modern _meta",
            )

    # ---- Modern era ------------------------------------------------------
    if state.era == "modern":
        meta, meta_error = parse_modern_meta()
        if meta_error is not None:
            return meta_error
        assert meta is not None

        if method_name == "server/discover":
            capabilities = {
                "tools": {"listChanged": False},
                "resources": {"listChanged": False},
                "extensions": {SKILLS_EXTENSION_ID: {}},
            }
            return ok(
                _modern_result(
                    {
                        "supportedVersions": [MODERN_PROTOCOL_VERSION],
                        "capabilities": capabilities,
                        "instructions": (
                            "OKF MCP Server. Use skill://okfoo/SKILL.md for the "
                            "canonical agent workflow. Modern era exposes the "
                            "okfoo tools, the static Skill resource, and the "
                            "Skills extension."
                        ),
                    },
                    cacheable=True,
                )
            )
        if method_name == "tools/list":
            tools = sorted(_tool_definitions(), key=lambda tool: tool.name)
            return ok(
                _modern_result(
                    {"tools": [_tool_dict(tool) for tool in tools]},
                    cacheable=True,
                )
            )
        if method_name == "tools/call":
            tool_name = params.get("name")
            if str(tool_name) not in {tool.name for tool in _tool_definitions()}:
                return error(
                    -32601,
                    f"tool {tool_name} is not available in modern era",
                )
            content, is_error = call_tool(tool_name, params.get("arguments") or {})
            return ok(
                _modern_result(
                    {"content": content, "isError": is_error}, cacheable=False
                )
            )
        if method_name == "resources/list":
            return ok(
                _modern_result({"resources": [_skill_resource()]}, cacheable=True)
            )
        if method_name == "resources/read":
            uri = str(params.get("uri", ""))
            if not uri.startswith("skill:"):
                return error(-32602, "Unsupported resource URI in modern era")
            if uri != SKILL_URI:
                return error(-32602, f"unknown resource: {uri}")
            return ok(
                _modern_result(
                    {
                        "contents": [
                            {
                                "uri": SKILL_URI,
                                "mimeType": "text/markdown",
                                "text": SKILL_MARKDOWN,
                            }
                        ]
                    },
                    cacheable=True,
                )
            )
        if method_name in {"skills/list", "skills/get"}:
            if not _has_skills_capability(meta):
                return error_with_data(
                    MISSING_CLIENT_CAPABILITY_CODE,
                    f"missing required client capability: {SKILLS_EXTENSION_ID}",
                    {"requiredCapability": SKILLS_EXTENSION_ID},
                )
            if method_name == "skills/list":
                return ok(
                    _modern_result({"skills": [_skill_descriptor()]}, cacheable=True)
                )
            uri = str(params.get("uri", ""))
            if uri != SKILL_URI:
                return error(-32602, "unknown skill URI")
            return ok(_modern_result({"skill": _skill_descriptor()}, cacheable=True))
        if method_name in {"prompts/list", "prompts/get", "ping"}:
            return error(
                -32601, f"Method {method_name} is not implemented in modern era"
            )
        return error(-32601, f"method not found: {method_name}")

    # ---- Legacy era ------------------------------------------------------
    if method_name in MODERN_ONLY_METHODS:
        return error(
            -32600,
            "method not available in legacy era; restart for modern 2026-07-28",
        )

    if method_name == "initialize":
        return ok(
            {
                "protocolVersion": LEGACY_PROTOCOL_VERSION,
                "capabilities": {"tools": {}, "resources": {}, "prompts": {}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            }
        )
    if method_name == "ping":
        return ok({})
    if method_name == "prompts/list":
        return ok(
            {
                "prompts": [
                    {
                        "name": prompt.name,
                        "description": prompt.description,
                        "arguments": list(prompt.arguments),
                    }
                    for prompt in PROMPTS
                ]
            }
        )
    if method_name == "prompts/get":
        name = str(params.get("name", ""))
        arguments = params.get("arguments") or {}
        if name == "okfoo-query":
            question = str(arguments.get("question", "")).strip()
            if not question:
                return error(-32602, "okfoo-query requires a question")
            text = (
                "Use okfoo_search to find relevant concepts, then okfoo_context "
                f"to read them in full before answering: {question}"
            )
            description = "Answer a question from the bundle."
        elif name == "okfoo-workflow":
            text = SKILL_MARKDOWN
            description = "Run the standard okfoo agent workflow."
        else:
            return error(-32602, f"unknown prompt: {name}")
        return ok(
            {
                "description": description,
                "messages": [
                    {"role": "user", "content": {"type": "text", "text": text}}
                ],
            }
        )
    if method_name == "resources/list":
        return ok({"resources": [_skill_resource()]})
    if method_name == "resources/read":
        uri = str(params.get("uri", ""))
        if uri != SKILL_URI:
            return error(-32602, f"unknown resource: {uri}")
        return ok(
            {
                "contents": [
                    {
                        "uri": SKILL_URI,
                        "mimeType": "text/markdown",
                        "text": SKILL_MARKDOWN,
                    }
                ]
            }
        )
    if method_name == "tools/list":
        return ok({"tools": [_tool_dict(tool) for tool in _tool_definitions()]})
    if method_name == "tools/call":
        tool_name = params.get("name")
        if str(tool_name) not in _tool_handlers():
            return error(-32602, f"unknown tool: {tool_name}")
        content, is_error = call_tool(tool_name, params.get("arguments") or {})
        if is_error:
            return ok({"content": content, "isError": True})
        return ok({"content": content})
    return error(-32601, f"method not found: {method_name}")


@beartype
def serve(bundle: BundleInput) -> None:
    """Serve MCP over stdio until EOF.

    The first request selects the era: a modern request carrying ``_meta``
    selects ``2026-07-28``; ``initialize`` selects legacy ``2024-11-05``.

    Args:
        bundle: Bundle root, or a name→root map for multi-bundle serving.
    """
    if isinstance(bundle, dict):
        bundles = {name: path.resolve() for name, path in bundle.items()}
    else:
        bundles = {bundle.name or "default": bundle.resolve()}
    state = ServerState()
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            response: dict[str, Any] | None = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": "parse error"},
            }
        else:
            response = handle_request(bundles, request, state=state)
        if response is not None:
            sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
            sys.stdout.flush()


__all__ = [
    "BundleInput",
    "LEGACY_PROTOCOL_VERSION",
    "MISSING_CLIENT_CAPABILITY_CODE",
    "MODERN_ONLY_METHODS",
    "MODERN_PROTOCOL_VERSION",
    "MODERN_TOOL_NAMES",
    "PROMPTS",
    "PROTOCOL_VERSION",
    "Prompt",
    "SERVER_NAME",
    "SERVER_VERSION",
    "SKILLS_EXTENSION_ID",
    "SKILL_MARKDOWN",
    "SKILL_URI",
    "ServerState",
    "TOOLS",
    "Tool",
    "UNSUPPORTED_PROTOCOL_VERSION_CODE",
    "handle_request",
    "serve",
]
