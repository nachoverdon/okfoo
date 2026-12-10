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
  at: '2026-12-10T14:52:59+00:00'
sources:
- id: source
  resource: /src/okfoo/agent.py
  title: src/okfoo/agent.py
  last_modified: '2026-12-10T14:52:59+00:00'
x-okfoo-source-hash: ea13b9cf94853744d3133fa200895ec8880f10ebb2f4a4ef4c8c1bcad9017bcb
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
| Bytes | 16153 |
| Lines | 466 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `Action` | 38 |
| function | `_server_entry` | 48 |
| function | `_opencode_entry` | 52 |
| function | `_json_payload` | 60 |
| function | `_skill_markdown` | 67 |
| function | `_rules_markdown` | 85 |
| function | `_codex_config` | 95 |
| function | `_agents_block` | 105 |
| function | `_plan_json` | 117 |
| function | `_plan_markdown` | 153 |
| function | `_plan_block` | 166 |
| function | `_plan_codex` | 195 |
| function | `_plan_agents_md` | 200 |
| function | `_plan_opencode` | 205 |
| function | `_remove_opencode` | 256 |
| function | `plan` | 282 |
| function | `apply` | 338 |
| function | `remove` | 357 |
| function | `_remove_json` | 402 |
| function | `_remove_markdown` | 423 |
| function | `_remove_block` | 434 |
| function | `status` | 451 |

## API Documentation

````text
[module] agent

Project-scoped agent integration (ported from okf ``agent``).

Installs deterministic, project-local configuration for Cursor, Claude Code,
Codex, Antigravity and OpenCode so their MCP clients can talk to
``okfoo mcp``. Ownership is explicit:
every managed file or block carries a non-secret marker, unknown keys and
comments are preserved, and an unowned conflict is reported instead of being
overwritten (there is no ``--force``).

[class] Action

A planned file action.

[function] _plan_block

Plan a marker-delimited block inside a possibly shared text file.

[function] plan

Build a read-only plan for the requested clients.

Args:
    repo: Repository root.
    clients: Clients to configure.

Returns:
    Planned actions, including conflicts. Nothing is written.

[function] apply

Apply non-conflicting actions. Idempotent: a second run is all no-ops.

Args:
    repo: Repository root.
    clients: Clients to configure.

Returns:
    The applied plan; conflicting actions are left byte-identical.

[function] remove

Remove managed configuration, leaving unowned files untouched.

[function] status

Return the current plan, labelled by action.
````

## Content

Excerpt of `src/okfoo/agent.py` (captured at generation).

```python
"""Project-scoped agent integration (ported from okf ``agent``).

Installs deterministic, project-local configuration for Cursor, Claude Code,
Codex, Antigravity and OpenCode so their MCP clients can talk to
``okfoo mcp``. Ownership is explicit:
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

Client = Literal["cursor", "claude", "codex", "antigravity", "opencode"]
Clients = tuple[Client, ...]
ActionKind = Literal["create", "update", "noop", "conflict", "remove"]

MARKER = "agentconfig-v1"
JSON_MARKER_KEY = "x-okfoo-managed"
MD_MARKER = f"<!-- OKFOO_MANAGED={MARKER} -->"
BLOCK_BEGIN = f"<!-- OKFOO_MANAGED:BEGIN {MARKER} -->"
BLOCK_END = "<!-- OKFOO_MANAGED:END -->"
TOML_BLOCK_BEGIN = f"# OKFOO_MANAGED:BEGIN {MARKER}"
TOML_BLOCK_END = "# OKFOO_MANAGED:END"

ALL_CLIENTS: Clients = ("cursor", "claude", "codex", "antigravity", "opencode")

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


def _opencode_entry() -> dict[str, object]:
    return {
        "type": "local",
        "command": ["okfoo", *_SERVER_ARGS],
        "enabled": True,
    }


def _json_payload() -> dict[str, object]:
    return {
        JSON_MARKER_KEY: MARKER,
        "mcpServers": {"okfoo": _server_entry()},
    }


def _skill_markdown() -> str:
    return (
        "---\n"
        "name: okfoo\n"
        "description: >-\n"
        "  Consult and validate this repository's OKF v0.3 knowledge bundle\n"
        "  via the okfoo MCP server.\n"
        "---\n"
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
    if current is not None and current != _server_entry():
        if not owned:
            return Action(
                client, path, "conflict", reason="mcpServers.okfoo is owned elsewhere"
            )
    servers["okfoo"] = _server_entry()
    merged = dict(existing)
    merged[JSON_MARKER_KEY] = MARKER
    merged["mcpServers"] = servers
    content = json.dumps(merged, indent=2, sort_keys=False) + "\n"
    action: ActionKind = (
        "noop" if content == path.read_text(encoding="utf-8") else "update"
    )
    return Action(client, path, action, content)


@beartype
def _plan_markdown(path: Path, client: Client, content: str, reason: str) -> Action:
    if not path.exists():
        return Action(client, path, "create", content, reason=reason)
    existing = path.read_text(encoding="utf-8")
    if MD_MARKER not in existing:
        return Action(
            client, path, "conflict", reason=f"{path.name} exists and is not managed"
        )
    action: ActionKind = "noop" if existing == content else "update"
    return Action(client, path, action, content, reason=reason)


@beartype
def _plan_block(
    path: Path,
    client: Client,
    block: str,
    begin: str,
    end: str,
    *,
    reason: str = "",
) -> Action:
    """Plan a marker-delimited block inside a possibly shared text file."""
    if not path.exists():
        return Action(client, path, "create", block, reason=reason)
    existing = path.read_text(encoding="utf-8")
    if begin in existing and end in existing:
        start = existing.index(begin)
        stop = existing.index(end) + len(end)
        updated = existing[:start] + block.rstrip("\n") + existing[stop:]
        if not updated.endswith("\n"):
            updated += "\n"
    elif begin in existing or end in existing:
        return Action(client, path, "conflict", reason="unbalanced managed block")
    else:
        separator = "" if existing.endswith("\n\n") or not existing else "\n"
        updated = existing + separator + block
    action: ActionKind = "noop" if updated == existing else "update"
    return Action(client, path, action, updated, reason=reason)


@beartype
def _plan_codex(path: Path) -> Action:
    return _plan_block(path, "codex", _codex_config(), TOML_BLOCK_BEGIN, TOML_BLOCK_END)


@beartype
def _plan_agents_md(path: Path) -> Action:
    return _plan_block(path, "codex", _agents_block(), BLOCK_BEGIN, BLOCK_END)


@beartype
def _plan_opencode(path: Path, client: Client) -> Action:
    payload: dict[str, object] = {
        "$schema": "https://opencode.ai/config.json",
        JSON_MARKER_KEY: MARKER,
        "mcp": {"okfoo": _opencode_entry()},
    }
    if not path.exists():
        return Action(client, path, "create", json.dumps(payload, indent=2) + "\n")
    try:
        existing = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return Action(client, path, "conflict", reason=f"invalid JSON: {exc}")
    if not isinstance(existing, dict):
        return Action(
            client, path, "conflict", reason="top-level JSON is not an object"
        )
    owned = existing.get(JSON_MARKER_KEY) == MARKER
    mcp = existing.get("mcp")
    if mcp is not None and not isinstance(mcp, dict):
        return Action(client, path, "conflict", reason="mcp is not an object")
    mcp = dict(mcp) if isinstance(mcp, dict) else {}

    servers = mcp.get("servers")
    if isinstance(servers, dict):
        current = servers.get("okfoo")
        if current is not None and current != _opencode_entry() and not owned:
            return Action(
                client, path, "conflict", reason="mcp.servers.okfoo is owned elsewhere"
            )
        servers = dict(servers)
        servers["okfoo"] = _opencode_entry()
        mcp["servers"] = servers
    else:
        current = mcp.get("okfoo")
        if current is not None and current != _opencode_entry() and not owned:
            return Action(
                client, path, "conflict", reason="mcp.okfoo is owned elsewhere"
            )
        mcp["okfoo"] = _opencode_entry()

    merged = dict(existing)
    merged[JSON_MARKER_KEY] = MARKER
    merged["mcp"] = mcp
    content = json.dumps(merged, indent=2) + "\n"
    action: ActionKind = (
        "noop" if content == path.read_text(encoding="utf-8") else "update"
    )
    return Action(client, path, action, content)


@beartype
def _remove_opencode(path: Path, client: Client) -> Action:
    if not path.exists():
        return Action(client, path, "noop", reason="absent")
    try:
        existing = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return Action(client, path, "noop", reason="unreadable, left untouched")
    if not isinstance(existing, dict) or existing.get(JSON_MARKER_KEY) != MARKER:
        return Action(client, path, "noop", reason="not managed")
    mcp = existing.get("mcp")
    if isinstance(mcp, dict):
        servers = mcp.get("servers")
        if isinstance(servers, dict):
            servers.pop("okfoo", None)
        mcp.pop("okfoo", None)
        if not mcp:
            existing.pop("mcp", None)
    existing.pop(JSON_MARKER_KEY, None)
    if set(existing) <= {"$schema"}:
        path.unlink()
        return Action(client, path, "remove")
    path.write_text(json.dumps(existing, indent=2) + "\n", encoding="utf-8")
    return Action(client, path, "remove")


@beartype
def plan(repo: Path, clients: Clients = ALL_CLIENTS) -> list[Action]:
    """Build a read-only plan for the requested clients.

    Args:
        repo: Repository root.
        clients: Clients to configure.

    Returns:
        Planned actions, including conflicts. Nothing is written.
    """
    repo = repo.resolve()
    actions: list[Action] = []
    for client in clients:
        if client == "cursor":
            actions.append(_plan_json(repo / ".cursor" / "mcp.json", "cursor"))
            actions.append(
                _plan_markdown(
                    repo / ".cursor" / "rules" / "okfoo.md",
                    "cursor",
                    _rules_markdown(),
                    "Cursor project rule",
                )
            )
        elif client == "claude":
            actions.append(_plan_json(repo / ".mcp.json", "claude"))
            actions.append(
                _plan_markdown(
                    repo / ".claude" / "skills" / "okfoo" / "SKILL.md",
                    "claude",
                    _skill_markdown(),
                    "Claude Code skill",
                )
            )
        elif client == "codex":
            actions.append(_plan_codex(repo / ".codex" / "config.toml"))
            actions.append(_plan_agents_md(repo / "AGENTS.md"))
        elif client == "antigravity":
            actions.append(
                _plan_json(repo / ".agents" / "mcp_config.json", "antigravity")
            )
            actions.append(
                _plan_markdown(
                    repo / ".agents" / "skills" / "okfoo" / "SKILL.md",
                    "antigravity",
                    _skill_markdown(),
                    "Antigravity skill",
                )
            )
        elif client == "opencode":
            actions.append(_plan_opencode(repo / "opencode.json", "opencode"))
        else:
            raise ValueError(f"unknown client {client!r}")
    return actions


@beartype
def apply(repo: Path, clients: Clients = ALL_CLIENTS) -> list[Action]:
    """Apply non-conflicting actions. Idempotent: a second run is all no-ops.

    Args:
        repo: Repository root.
        clients: Clients to configure.

    Returns:
        The applied plan; conflicting actions are left byte-identical.
    """
    actions = plan(repo, clients)
    for action in actions:
        if action.action in {"create", "update"} and action.content is not None:
            action.path.parent.mkdir(parents=True, exist_ok=True)
            action.path.write_text(action.content, encoding="utf-8")
    return actions


@beartype
def remove(repo: Path, clients: Clients = ALL_CLIENTS) -> list[Action]:
    """Remove managed configuration, leaving unowned files untouched."""
    repo = repo.resolve()
    removed: list[Action] = []
    for client in clients:
        if client == "cursor":
            removed.append(_remove_json(repo / ".cursor" / "mcp.json", "cursor"))
            removed.append(
                _remove_markdown(repo / ".cursor" / "rules" / "okfoo.md", "cursor")
            )
        elif client == "claude":
            removed.append(_remove_json(repo / ".mcp.json", "claude"))
            removed.append(
                _remove_markdown(
                    repo / ".claude" / "skills" / "okfoo" / "SKILL.md", "claude"
                )
            )
        elif client == "codex":
            removed.append(
                _remove_block(
                    repo / ".codex" / "config.toml",
                    "codex",
                    TOML_BLOCK_BEGIN,
                    TOML_BLOCK_END,
                )
            )
            removed.append(
                _remove_block(repo / "AGENTS.md", "codex", BLOCK_BEGIN, BLOCK_END)
            )
        elif client == "antigravity":
            removed.append(
                _remove_json(repo / ".agents" / "mcp_config.json", "antigravity")
            )
            removed.append(
                _remove_markdown(
                    repo / ".agents" / "skills" / "okfoo" / "SKILL.md",
                    "antigravity",
                )
            )
        elif client == "opencode":
            removed.append(_remove_opencode(repo / "opencode.json", "opencode"))
    return removed


@beartype
def _remove_json(path: Path, client: Client) -> Action:
    if not path.exists():
        return Action(client, path, "noop", reason="absent")
    try:
        existing = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return Action(client, path, "noop", reason="unreadable, left untouched")
    if not isinstance(existing, dict) or existing.get(JSON_MARKER_KEY) != MARKER:
        return Action(client, path, "noop", reason="not managed")
    servers = existing.get("mcpServers")
    if isinstance(servers, dict):
        servers.pop("okfoo", None)
    existing.pop(JSON_MARKER_KEY, None)
    if isinstance(servers, dict) and not servers and set(existing) == {"mcpServers"}:
        path.unlink()
        return Action(client, path, "remove")
    path.write_text(json.dumps(existing, indent=2) + "\n", encoding="utf-8")
    return Action(client, path, "remove")


@beartype
def _remove_markdown(path: Path, client: Client) -> Action:
    if not path.exists():
        return Action(client, path, "noop", reason="absent")
    existing = path.read_text(encoding="utf-8")
    if MD_MARKER not in existing:
        return Action(client, path, "noop", reason="not managed")
    path.unlink()
    return Action(client, path, "remove")


@beartype
def _remove_block(path: Path, client: Client, begin: str, end: str) -> Action:
    if not path.exists():
        return Action(client, path, "noop", reason="absent")
    existing = path.read_text(encoding="utf-8")
    if begin not in existing or end not in existing:
        return Action(client, path, "noop", reason="no managed block")
    start = existing.index(begin)
    stop = existing.index(end) + len(end)
    updated = (existing[:start] + existing[stop:]).strip()
    if updated:
        path.write_text(updated + "\n", encoding="utf-8")
    else:
        path.unlink()
    return Action(client, path, "remove")


@beartype
def status(repo: Path, clients: Clients = ALL_CLIENTS) -> list[Action]:
    """Return the current plan, labelled by action."""
    return plan(repo, clients)


__all__ = [
    "ALL_CLIENTS",
    "Action",
    "ActionKind",
    "Client",
    "Clients",
    "apply",
    "plan",
    "remove",
    "status",
]
```
