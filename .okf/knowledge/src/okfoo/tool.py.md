---
type: Source
title: tool.py
description: Source file src/okfoo/tool.py (python).
resource: /src/okfoo/tool.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /src/okfoo/tool.py
  title: src/okfoo/tool.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: bb82530d2b6d2ce7fab288dc51aedca2ad881fd3e682833213164786c45f761f
okf_id: okf_23f5dd5bf22263b3aa8f1008a0904e67
---

# Overview

Auto-generated concept for `src/okfoo/tool.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/tool.py` |
| Bytes | 11044 |
| Lines | 363 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `ManifestItem` | 26 |
| method | `ManifestItem.to_dict` | 42 |
| function | `governance_of` | 75 |
| function | `code_refs_of` | 88 |
| function | `_estimated_tokens` | 109 |
| function | `_pattern_matches` | 119 |
| function | `manifest_item` | 142 |
| function | `manifest` | 161 |
| function | `context` | 236 |
| function | `stale_refs` | 258 |
| function | `memory_check` | 301 |

## Content

Excerpt of `src/okfoo/tool.py` (captured at generation).

```python
"""Agent-facing read-only tool surface (ported from okf ``tool``).

Metadata-only manifest listing, context retrieval by stable reference, and
read-only duplicate detection. None of these write to the bundle.
"""

from __future__ import annotations

import math
import os
import re
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any, Literal

from beartype import beartype

from okfoo.search import tokenize
from okfoo.spec import Concept

GOVERNANCE_LEVELS: frozenset[str] = frozenset({"constraint", "hold", "context"})
ManifestMode = Literal["summary", "hit", "full"]


@dataclass(frozen=True)
class ManifestItem:
    """One metadata-only manifest entry."""

    id: str | None
    path: str
    type: str
    title: str
    description: str | None
    tags: tuple[str, ...]
    status: str
    trust: str
    stale: bool | None
    governance: str
    code_refs: tuple[str, ...]
    estimated_tokens: int

    def to_dict(self, mode: ManifestMode = "full") -> dict[str, Any]:
        """Render the item at the requested disclosure level."""
        base: dict[str, Any] = {
            "id": self.id,
            "path": self.path,
            "type": self.type,
            "title": self.title,
            "governance": self.governance,
            "description": (self.description or "")[:80],
        }
        if mode == "summary":
            return base
        base.update(
            {
                "tags": list(self.tags),
                "code_refs": list(self.code_refs),
                "status": self.status,
                "stale": self.stale,
            }
        )
        if mode == "hit":
            return base
        base.update(
            {
                "description": self.description,
                "trust": self.trust,
                "estimated_tokens": self.estimated_tokens,
            }
        )
        return base


@beartype
def governance_of(concept: Concept) -> str:
    """Return the governance level, defaulting to ``context``."""
    raw = concept.frontmatter.get("governance")
    if isinstance(raw, str) and raw in GOVERNANCE_LEVELS:
        return raw
    if isinstance(raw, dict):
        level = raw.get("level")
        if isinstance(level, str) and level in GOVERNANCE_LEVELS:
            return level
    return "context"


@beartype
def code_refs_of(concept: Concept) -> tuple[str, ...]:
    """Return the ``code_refs`` patterns, rejecting malformed entries."""
    raw = concept.frontmatter.get("code_refs")
    if not isinstance(raw, (list, tuple)):
        return ()
    result: list[str] = []
    for item in raw:
        if not isinstance(item, str):
            continue
        if (
            item.startswith("/")
            or ".." in item.split("/")
            or "\x00" in item
            or "\\" in item
        ):
            continue
        result.append(item)
    return tuple(result)


@beartype
def _estimated_tokens(concept: Concept) -> int:
    if concept.path is not None:
        try:
            return math.ceil(concept.path.stat().st_size / 4)
        except OSError:
            pass
    return math.ceil(len(concept.body.encode("utf-8")) / 4)


@beartype
def _pattern_matches(pattern: str, path: str) -> bool:
    regex = ""
```
