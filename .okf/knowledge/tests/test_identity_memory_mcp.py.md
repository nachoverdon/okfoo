---
type: Source
title: test_identity_memory_mcp.py
description: Source file tests/test_identity_memory_mcp.py (python).
resource: /tests/test_identity_memory_mcp.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /tests/test_identity_memory_mcp.py
  title: tests/test_identity_memory_mcp.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: 0d413d0addaeffed4216f3e22b0b80ef65a71a2cb550c54b42ff8a2de68a590e
okf_id: okf_5885e0477221023b3c4aad76f598d106
---

# Overview

Auto-generated concept for `tests/test_identity_memory_mcp.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_identity_memory_mcp.py` |
| Bytes | 3272 |
| Lines | 98 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `test_derive_id_is_valid_and_stable` | 13 |
| function | `test_ensure_ids_apply_and_resolve` | 22 |
| function | `test_ensure_ids_is_idempotent` | 32 |
| function | `test_memory_review_workflow` | 38 |
| function | `test_memory_compare_and_set_conflict` | 60 |
| function | `test_mcp_initialize_and_tools` | 73 |

## API Documentation

````text
[module] test_identity_memory_mcp

Tests for identity, temporal memory and MCP dispatch.
````

## Content

Excerpt of `tests/test_identity_memory_mcp.py` (captured at generation).

```python
"""Tests for identity, temporal memory and MCP dispatch."""

from __future__ import annotations

import json
from pathlib import Path

from okfoo.identity import derive_id, ensure_ids, is_valid_id, resolve_ref
from okfoo.memory import review, review_queue, view_memories
from okfoo.parser import load_bundle, parse_concept


def test_derive_id_is_valid_and_stable(bundle: Path) -> None:
    concept = parse_concept(bundle / "one.md", root=bundle)
    assert concept is not None
    first = derive_id(concept)
    second = derive_id(concept)
    assert first == second
    assert is_valid_id(first)


def test_ensure_ids_apply_and_resolve(bundle: Path) -> None:
    report = ensure_ids(bundle, apply=True)
    assert report.planned
    assert report.applied
    concept = parse_concept(bundle / "one.md", root=bundle)
    assert concept is not None and concept.okf_id is not None
    resolved = resolve_ref(bundle, f"okf://concept/{concept.okf_id}")
    assert resolved == (bundle / "one.md").resolve()


def test_ensure_ids_is_idempotent(bundle: Path) -> None:
    ensure_ids(bundle, apply=True)
    second = ensure_ids(bundle, apply=True)
    assert second.planned == {}


def test_memory_review_workflow(bundle: Path) -> None:
    path = bundle / "proposal.md"
    path.write_text(
        "---\n"
        "type: Note\n"
        "title: Proposal\n"
        "okf_id: okf_11111111111111111111111111111111\n"
        "memory_state: proposed\n"
        "memory_confidence: 0.8\n"
        "---\n\nBody.\n",
        encoding="utf-8",
    )
    queue = review_queue(load_bundle(bundle))
    assert any(v.concept.path == path.resolve() for v in queue)

    updated = review(path, action="approve", expected_state="proposed", bundle=bundle)
    assert updated.frontmatter["memory_state"] == "active"

    current = view_memories(load_bundle(bundle), view="current")
    assert any(v.concept.path == path.resolve() for v in current)


def test_memory_compare_and_set_conflict(bundle: Path) -> None:
    path = bundle / "proposal.md"
    path.write_text(
        "---\ntype: Note\nmemory_state: proposed\n---\n\nBody.\n", encoding="utf-8"
    )
    try:
        review(path, action="approve", expected_state="active", bundle=bundle)
    except Exception as exc:  # MemoryError_
        assert "conflict" in str(exc)
    else:  # pragma: no cover
        raise AssertionError("expected a state conflict")


def test_mcp_initialize_and_tools(bundle: Path) -> None:
    from okfoo.mcp import handle_request

    response = handle_request(
        bundle, {"jsonrpc": "2.0", "id": 1, "method": "initialize"}
    )
    assert response is not None
    assert response["result"]["serverInfo"]["name"] == "okfoo"

    tools = handle_request(bundle, {"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    assert tools is not None
    names = {tool["name"] for tool in tools["result"]["tools"]}
    assert "okfoo_search" in names

    call = handle_request(
        bundle,
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "okfoo_search", "arguments": {"query": "caching"}},
        },
    )
    assert call is not None
    payload = json.loads(call["result"]["content"][0]["text"])
    assert payload["hits"]
```
