---
type: Source
title: agent.py
description: Source file src/okfoo/agent.py (python).
resource: /src/okfoo/agent.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /src/okfoo/agent.py
  title: src/okfoo/agent.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: b8e3fedc2a1f1b185ff74872c13940fd706f28c42eeac1d30ed603d25ec6fc1f
okf_id: okf_669ad51229bb6924af38369b837728db
---

# Overview

Auto-generated concept for `src/okfoo/agent.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/agent.py` |
| Bytes | 11685 |
| Lines | 348 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `Action` | 37 |
| function | `_server_entry` | 47 |
| function | `_json_payload` | 51 |
| function | `_skill_markdown` | 58 |
| function | `_rules_markdown` | 70 |
| function | `_codex_config` | 80 |
| function | `_agents_block` | 90 |
| function | `_plan_json` | 102 |
| function | `_plan_markdown` | 138 |
| function | `_plan_block` | 151 |
| function | `_plan_codex` | 180 |
| function | `_plan_agents_md` | 185 |
| function | `plan` | 190 |
| function | `apply` | 232 |
| function | `remove` | 251 |
| function | `_remove_json` | 284 |
| function | `_remove_markdown` | 305 |
| function | `_remove_block` | 316 |
| function | `status` | 333 |

## Content

Excerpt of `src/okfoo/agent.py` (captured at generation).

```python
"""Project-scoped agent integration (ported from okf ``agent``).

Installs deterministic, project-local configuration for Cursor, Claude Code and
Codex so their MCP clients can talk to ``okfoo mcp``. Ownership is explicit:
every managed file or block carries a non-secret marker, unknown keys and
comments are preserved, and an unowned conflict is reported instead of being
overwritten (there is no ``--force``).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from beartype import beartype

Client = Literal["cursor", "claude", "codex"]
Clients = tuple[Client, ...]
ActionKind = Literal["create", "update", "noop", "conflict", "remove"]

MARKER = "agentconfig-v1"
JSON_MARKER_KEY = "x-okfoo-managed"
MD_MARKER = f"<!-- OKFOO_MANAGED={MARKER} -->"
BLOCK_BEGIN = f"<!-- OKFOO_MANAGED:BEGIN {MARKER} -->"
BLOCK_END = "<!-- OKFOO_MANAGED:END -->"
TOML_BLOCK_BEGIN = f"# OKFOO_MANAGED:BEGIN {MARKER}"
TOML_BLOCK_END = "# OKFOO_MANAGED:END"

ALL_CLIENTS: Clients = ("cursor", "claude", "codex")

_SERVER_ARGS = ["mcp", "--bundle", ".okf/knowledge"]


@dataclass(frozen=True)
class Action:
    """A planned file action."""

    client: Client
    path: Path
    action: ActionKind
    content: str | None = None
    reason: str = ""


def _server_entry() -> dict[str, object]:
    return {"command": "okfoo", "args": list(_SERVER_ARGS)}


def _json_payload() -> dict[str, object]:
    return {
        JSON_MARKER_KEY: MARKER,
        "mcpServers": {"okfoo": _server_entry()},
    }


def _skill_markdown() -> str:
    return (
        f"{MD_MARKER}\n"
        "# okfoo knowledge base\n\n"
        "Use the `okfoo` MCP server to consult this repository's OKF bundle.\n\n"
        "1. Call `okfoo_status` to confirm the bundle is present.\n"
        "2. Call `okfoo_search` before answering questions about the project.\n"
        "3. Call `okfoo_context` to read a concept in full.\n"
        "4. Call `okfoo_validate` before proposing knowledge changes.\n"
    )


def _rules_markdown() -> str:
    return (
        f"{MD_MARKER}\n"
        "# okfoo rules\n\n"
        "- Prefer `okfoo_search` over guessing about this codebase.\n"
        "- Cite concept paths returned by the MCP tools.\n"
        "- Never mutate the bundle over MCP; use the `okfoo` CLI.\n"
    )


def _codex_config() -> str:
    return (
        f"{TOML_BLOCK_BEGIN}\n"
        "[mcp_servers.okfoo]\n"
        'command = "okfoo"\n'
        f"args = {json.dumps(_SERVER_ARGS)}\n"
        f"{TOML_BLOCK_END}\n"
    )


def _agents_block() -> str:
    return (
        f"{BLOCK_BEGIN}\n"
        "## okfoo\n\n"
        "This repository has an OKF v0.3 knowledge bundle at `.okf/knowledge`.\n"
        "Use the `okfoo` MCP server (`okfoo_search`, `okfoo_context`,\n"
        "`okfoo_validate`) before answering questions about the project.\n"
        f"{BLOCK_END}\n"
    )


@beartype
def _plan_json(path: Path, client: Client) -> Action:
    if not path.exists():
        return Action(
            client, path, "create", json.dumps(_json_payload(), indent=2) + "\n"
        )
    try:
        existing = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return Action(client, path, "conflict", reason=f"invalid JSON: {exc}")
    if not isinstance(existing, dict):
        return Action(
            client, path, "conflict", reason="top-level JSON is not an object"
        )
    owned = existing.get(JSON_MARKER_KEY) == MARKER
    servers = existing.get("mcpServers")
    if servers is not None and not isinstance(servers, dict):
        return Action(client, path, "conflict", reason="mcpServers is not an object")
    servers = dict(servers) if isinstance(servers, dict) else {}
    current = servers.get("okfoo")
```
