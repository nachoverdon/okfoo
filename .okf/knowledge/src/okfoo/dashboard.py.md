---
type: Source
title: dashboard.py
description: Source file src/okfoo/dashboard.py (python).
resource: /src/okfoo/dashboard.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /src/okfoo/dashboard.py
  title: src/okfoo/dashboard.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: 6779649ba5a7c9c6bb8f3d3ef14eefaa8cc3f9e7a6ec3c25811eda0444fe754e
okf_id: okf_a810c09cd33a41b6e22e28cacf278a51
---

# Overview

Auto-generated concept for `src/okfoo/dashboard.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/dashboard.py` |
| Bytes | 10500 |
| Lines | 301 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_concept_nodes` | 32 |
| function | `_path_field_values` | 48 |
| function | `build_graph` | 64 |
| function | `build_status` | 107 |
| class | `_Handler` | 198 |
| method | `_Handler.log_message` | 201 |
| method | `_Handler._send` | 205 |
| method | `_Handler._json` | 212 |
| method | `_Handler.do_GET` | 219 |
| function | `make_server` | 264 |
| function | `serve` | 283 |

## Content

Excerpt of `src/okfoo/dashboard.py` (captured at generation).

```python
"""Read-only web dashboard for an OKF bundle.

A dependency-free ``http.server`` app with a tiny JSON API and a single-page
HTML view: status, concept list, bundle graph and lexical search. It is meant
for local inspection only (bind to localhost by default).
"""

from __future__ import annotations

import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from beartype import beartype

from okfoo.parser import load_bundle
from okfoo.search import search as search_concepts
from okfoo.spec import Concept, resolve_target

_MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
_PATH_FIELDS = (
    "resource",
    "computation",
    "superseded_by",
)


@beartype
def _concept_nodes(concepts: list[Concept]) -> list[dict[str, Any]]:
    return [
        {
            "id": c.concept_id,
            "title": c.title or (c.path.stem if c.path else c.type),
            "type": c.type,
            "status": c.status,
            "trust": c.trust_tier().value,
            "stale": c.is_stale,
            "tags": list(c.tags),
        }
        for c in concepts
    ]


@beartype
def _path_field_values(concept: Concept) -> list[str]:
    values: list[str] = []
    for key in _PATH_FIELDS:
        raw = concept.frontmatter.get(key)
        if isinstance(raw, str):
            values.append(raw)
    for source in concept.sources:
        values.append(source.resource)
    if concept.executor is not None:
        values.append(concept.executor.resource)
    if concept.attester is not None:
        values.append(concept.attester.resource)
    return values


@beartype
def build_graph(concepts: list[Concept], root: Path) -> dict[str, Any]:
    """Build the bundle graph from links and path fields (v0.3 §6.4)."""
    known = {c.resolve().as_posix() for c in [c.path for c in concepts if c.path]}
    by_path = {c.path.resolve().as_posix(): c for c in concepts if c.path}
    edges: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()

    def add_edge(source: Concept, target_path: Path) -> None:
        target = by_path.get(target_path.as_posix())
        if target is None or target.concept_id is None or source.concept_id is None:
            return
        key = (source.concept_id, target.concept_id)
        if key in seen:
            return
        seen.add(key)
        edges.append({"source": source.concept_id, "target": target.concept_id})

    for concept in concepts:
        if concept.path is None:
            continue
        for match in _MD_LINK_RE.finditer(concept.body):
            resolved = resolve_target(
                match.group(1), source_file=concept.path, bundle_root=root
            )
            if (
                resolved is not None
                and resolved[0] == "in-bundle"
                and resolved[1] is not None
            ):
                add_edge(concept, resolved[1].resolve())
        for value in _path_field_values(concept):
            resolved = resolve_target(value, source_file=concept.path, bundle_root=root)
            if (
                resolved is not None
                and resolved[0] == "in-bundle"
                and resolved[1] is not None
            ):
                add_edge(concept, resolved[1].resolve())

    return {"nodes": _concept_nodes(concepts), "edges": edges, "known": sorted(known)}


@beartype
def build_status(concepts: list[Concept], root: Path) -> dict[str, Any]:
    """Return dashboard status data."""
    by_type: dict[str, int] = {}
    by_trust: dict[str, int] = {}
    stales = 0
    for concept in concepts:
        by_type[concept.type] = by_type.get(concept.type, 0) + 1
        trust = concept.trust_tier().value
        by_trust[trust] = by_trust.get(trust, 0) + 1
        if concept.is_stale:
            stales += 1
    return {
        "bundle": str(root),
        "concepts": len(concepts),
```
