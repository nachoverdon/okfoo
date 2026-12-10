---
type: Source
title: test_agent_dashboard.py
description: Source file tests/test_agent_dashboard.py (python).
resource: /tests/test_agent_dashboard.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T11:43:02+00:00'
sources:
- id: source
  resource: /tests/test_agent_dashboard.py
  title: tests/test_agent_dashboard.py
  last_modified: '2026-12-10T11:43:02+00:00'
x-okfoo-source-hash: 3b46c5c8d15ac33659704dec5eb82b269897adca5b31fbb89d39148d156be36a
okf_id: okf_f12d838a8a14939d2a1b5b187a36d1da
---

# Overview

Auto-generated concept for `tests/test_agent_dashboard.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_agent_dashboard.py` |
| Bytes | 3757 |
| Lines | 96 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `test_agent_plan_apply_idempotent_and_remove` | 13 |
| function | `test_agent_preserves_unknown_keys` | 40 |
| function | `test_agent_conflict_is_not_overwritten` | 50 |
| function | `test_agent_opencode_preserves_other_servers` | 61 |
| function | `test_agent_agents_md_block_preserved` | 75 |
| function | `test_dashboard_graph_and_status` | 87 |

## API Documentation

````text
[module] test_agent_dashboard

Tests for agent configuration and the dashboard data layer.
````

## Content

Excerpt of `tests/test_agent_dashboard.py` (captured at generation).

```python
"""Tests for agent configuration and the dashboard data layer."""

from __future__ import annotations

import json
from pathlib import Path

from okfoo import agent
from okfoo.dashboard import build_graph, build_status
from okfoo.parser import load_bundle


def test_agent_plan_apply_idempotent_and_remove(tmp_path: Path) -> None:
    plan = agent.plan(tmp_path)
    assert plan
    assert all(
        action.action in {"create", "update", "noop", "conflict"} for action in plan
    )

    first = agent.apply(tmp_path)
    assert any(a.action == "create" for a in first)
    assert (tmp_path / ".mcp.json").exists()
    assert (tmp_path / ".cursor" / "mcp.json").exists()
    assert (tmp_path / ".codex" / "config.toml").exists()
    assert (tmp_path / ".agents" / "mcp_config.json").exists()
    assert (tmp_path / "opencode.json").exists()
    assert "OKFOO_MANAGED" in (tmp_path / "AGENTS.md").read_text(encoding="utf-8")

    second = agent.apply(tmp_path)
    assert all(a.action == "noop" for a in second)

    removed = agent.remove(tmp_path)
    assert removed
    assert not (tmp_path / ".mcp.json").exists()
    assert not (tmp_path / ".cursor" / "mcp.json").exists()
    assert not (tmp_path / ".agents" / "mcp_config.json").exists()
    assert not (tmp_path / "opencode.json").exists()


def test_agent_preserves_unknown_keys(tmp_path: Path) -> None:
    existing = {"mcpServers": {"other": {"command": "other"}}, "custom": True}
    (tmp_path / ".mcp.json").write_text(json.dumps(existing), encoding="utf-8")
    agent.apply(tmp_path, clients=("claude",))
    merged = json.loads((tmp_path / ".mcp.json").read_text(encoding="utf-8"))
    assert merged["custom"] is True
    assert merged["mcpServers"]["other"] == {"command": "other"}
    assert merged["mcpServers"]["okfoo"]["command"] == "okfoo"


def test_agent_conflict_is_not_overwritten(tmp_path: Path) -> None:
    conflicting = {
        "mcpServers": {"okfoo": {"command": "somebody-else"}},
    }
    path = tmp_path / ".mcp.json"
    path.write_text(json.dumps(conflicting), encoding="utf-8")
    actions = agent.apply(tmp_path, clients=("claude",))
    assert any(a.action == "conflict" for a in actions)
    assert json.loads(path.read_text(encoding="utf-8")) == conflicting


def test_agent_opencode_preserves_other_servers(tmp_path: Path) -> None:
    existing = {
        "$schema": "https://opencode.ai/config.json",
        "mcp": {"other": {"type": "local", "command": ["other"]}},
    }
    path = tmp_path / "opencode.json"
    path.write_text(json.dumps(existing), encoding="utf-8")
    agent.apply(tmp_path, clients=("opencode",))
    merged = json.loads(path.read_text(encoding="utf-8"))
    assert merged["mcp"]["other"] == {"type": "local", "command": ["other"]}
    assert merged["mcp"]["okfoo"]["type"] == "local"
    assert merged["mcp"]["okfoo"]["command"][0] == "okfoo"


def test_agent_agents_md_block_preserved(tmp_path: Path) -> None:
    path = tmp_path / "AGENTS.md"
    path.write_text("# Existing\n\nKeep me.\n", encoding="utf-8")
    agent.apply(tmp_path, clients=("codex",))
    content = path.read_text(encoding="utf-8")
    assert "Keep me." in content
    assert "OKFOO_MANAGED:BEGIN" in content
    agent.remove(tmp_path, clients=("codex",))
    assert "Keep me." in path.read_text(encoding="utf-8")
    assert "OKFOO_MANAGED" not in path.read_text(encoding="utf-8")


def test_dashboard_graph_and_status(bundle: Path) -> None:
    concepts = load_bundle(bundle)
    graph = build_graph(concepts, bundle)
    assert graph["nodes"]
    assert any(
        edge["source"] == "two" and edge["target"] == "one" for edge in graph["edges"]
    )
    stats = build_status(concepts, bundle)
    assert stats["concepts"] == 2
    assert stats["edges"] >= 1
```
