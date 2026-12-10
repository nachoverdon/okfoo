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

## API Documentation

````text
[module] tool

Agent-facing read-only tool surface (ported from okf ``tool``).

Metadata-only manifest listing, context retrieval by stable reference, and
read-only duplicate detection. None of these write to the bundle.

[class] ManifestItem

One metadata-only manifest entry.

[method] ManifestItem.to_dict

Render the item at the requested disclosure level.

[function] governance_of

Return the governance level, defaulting to ``context``.

[function] code_refs_of

Return the ``code_refs`` patterns, rejecting malformed entries.

[function] manifest_item

Build a :class:`ManifestItem` from a concept.

[function] manifest

List concept metadata without reading bodies.

Within a dimension filters OR together; across dimensions they AND.

Args:
    concepts: Bundle concepts.
    limit: Maximum items (1..500).
    offset: Pagination offset.
    types: Accepted concept types.
    tags: Required tags (any-of).
    for_path: Keep concepts whose ``code_refs`` match this path.
    governance: Accepted governance levels.
    mode: Progressive-disclosure mode.
    max_tokens: Optional token budget over the rendered items.

Returns:
    A dict with ``items``, ``total``, ``offset``, ``limit`` and budget
    metadata.

[function] context

Return full concepts matching stable IDs, concept IDs or paths.

[function] stale_refs

Report ``code_refs`` patterns that match no file on disk.

Args:
    concepts: Bundle concepts.
    repo_root: Repository root to scan.
    max_entries: Safety cap on scanned files.

Returns:
    ``{"complete": bool, "stale": [{"path", "ref"}], "scanned": int}``.
    When the cap is hit, ``complete`` is False rather than silently empty.

[function] memory_check

Find possible duplicate durable memories (read-only).

Builds a token set from the query and each durable concept body, then ranks
by Jaccard similarity. Only ``note``/``event``/``feedback`` concepts (or
concepts carrying memory fields) are considered.
````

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
    i = 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            regex += "(?:.*/)?"
            i += 3
        elif pattern.startswith("**", i):
            regex += ".*"
            i += 2
        elif pattern[i] == "*":
            regex += "[^/]*"
            i += 1
        elif pattern[i] == "?":
            regex += "[^/]"
            i += 1
        else:
            regex += re.escape(pattern[i])
            i += 1
    return re.fullmatch(regex, path) is not None


@beartype
def manifest_item(concept: Concept) -> ManifestItem:
    """Build a :class:`ManifestItem` from a concept."""
    return ManifestItem(
        id=concept.okf_id,
        path=concept.concept_id or (str(concept.path) if concept.path else ""),
        type=concept.type,
        title=concept.title or (concept.path.stem if concept.path else concept.type),
        description=concept.description,
        tags=concept.tags,
        status=concept.status,
        trust=concept.trust_tier().value,
        stale=concept.is_stale,
        governance=governance_of(concept),
        code_refs=code_refs_of(concept),
        estimated_tokens=_estimated_tokens(concept),
    )


@beartype
def manifest(
    concepts: list[Concept],
    *,
    limit: int = 100,
    offset: int = 0,
    types: tuple[str, ...] = (),
    tags: tuple[str, ...] = (),
    for_path: str | None = None,
    governance: tuple[str, ...] = (),
    mode: ManifestMode = "full",
    max_tokens: int | None = None,
) -> dict[str, Any]:
    """List concept metadata without reading bodies.

    Within a dimension filters OR together; across dimensions they AND.

    Args:
        concepts: Bundle concepts.
        limit: Maximum items (1..500).
        offset: Pagination offset.
        types: Accepted concept types.
        tags: Required tags (any-of).
        for_path: Keep concepts whose ``code_refs`` match this path.
        governance: Accepted governance levels.
        mode: Progressive-disclosure mode.
        max_tokens: Optional token budget over the rendered items.

    Returns:
        A dict with ``items``, ``total``, ``offset``, ``limit`` and budget
        metadata.
    """
    limit = max(1, min(limit, 500))
    offset = max(0, offset)
    items: list[ManifestItem] = []
    for concept in sorted(concepts, key=lambda c: c.concept_id or ""):
        if types and concept.type not in types:
            continue
        if tags and not (set(tags) & set(concept.tags)):
            continue
        if governance and governance_of(concept) not in governance:
            continue
        if for_path is not None:
            refs = code_refs_of(concept)
            if not any(_pattern_matches(pattern, for_path) for pattern in refs):
                continue
        items.append(manifest_item(concept))

    total = len(items)
    window = items[offset : offset + limit]
    rendered = [item.to_dict(mode) for item in window]

    result: dict[str, Any] = {
        "total": total,
        "offset": offset,
        "limit": limit,
        "mode": mode,
        "items": rendered,
    }
    if max_tokens is not None and max_tokens > 0:
        kept: list[dict[str, Any]] = []
        used = 0
        for item in rendered:
            cost = max(1, math.ceil(len(str(item).encode("utf-8")) / 4))
            if used + cost > max_tokens:
                break
            kept.append(item)
            used += cost
        result["items"] = kept
        result["used_tokens"] = used
        result["omitted_count"] = len(rendered) - len(kept)
        result["truncated"] = bool(result["omitted_count"])
    return result


@beartype
def context(concepts: list[Concept], refs: tuple[str, ...]) -> list[dict[str, Any]]:
    """Return full concepts matching stable IDs, concept IDs or paths."""
    wanted = set(refs)
    result: list[dict[str, Any]] = []
    for concept in concepts:
        identifiers = {concept.okf_id, concept.concept_id, str(concept.path)}
        if identifiers & wanted:
            result.append(
                {
                    "id": concept.okf_id,
                    "path": concept.concept_id,
                    "type": concept.type,
                    "title": concept.title,
                    "status": concept.status,
                    "trust": concept.trust_tier().value,
                    "body": concept.body,
                }
            )
    return result


@beartype
def stale_refs(
    concepts: list[Concept],
    repo_root: Path,
    *,
    max_entries: int = 50_000,
) -> dict[str, Any]:
    """Report ``code_refs`` patterns that match no file on disk.

    Args:
        concepts: Bundle concepts.
        repo_root: Repository root to scan.
        max_entries: Safety cap on scanned files.

    Returns:
        ``{"complete": bool, "stale": [{"path", "ref"}], "scanned": int}``.
        When the cap is hit, ``complete`` is False rather than silently empty.
    """
    root = repo_root.resolve()
    files: list[str] = []
    complete = True
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames[:] = [d for d in dirnames if not d.startswith(".")]
        for name in filenames:
            files.append(
                PurePosixPath(
                    (Path(dirpath) / name).relative_to(root).as_posix()
                ).as_posix()
            )
            if len(files) >= max_entries:
                complete = False
                break
        if not complete:
            break

    stale: list[dict[str, str]] = []
    for concept in concepts:
        for ref in code_refs_of(concept):
            if not any(_pattern_matches(ref, path) for path in files):
                stale.append({"path": concept.concept_id or "", "ref": ref})
    return {"complete": complete, "scanned": len(files), "stale": stale}


@beartype
def memory_check(
    concepts: list[Concept],
    query: str,
    *,
    threshold: float = 0.25,
    top_k: int = 3,
) -> dict[str, Any]:
    """Find possible duplicate durable memories (read-only).

    Builds a token set from the query and each durable concept body, then ranks
    by Jaccard similarity. Only ``note``/``event``/``feedback`` concepts (or
    concepts carrying memory fields) are considered.
    """
    query_tokens = set(tokenize(query))
    if not query_tokens:
        return {"verdict": "no_similar", "candidates": []}
    candidates: list[tuple[float, Concept]] = []
    for concept in concepts:
        if concept.type.strip().lower() not in {
            "note",
            "event",
            "feedback",
        } and not any(
            key in concept.frontmatter
            for key in ("memory_state", "memory_relation", "memory_confidence")
        ):
            continue
        doc_tokens = set(tokenize(f"{concept.title or ''} {concept.body}"))
        if not doc_tokens:
            continue
        union = query_tokens | doc_tokens
        jaccard = len(query_tokens & doc_tokens) / len(union) if union else 0.0
        if jaccard >= threshold:
            candidates.append((jaccard, concept))
    candidates.sort(key=lambda pair: (-pair[0], pair[1].concept_id or ""))
    top = candidates[:top_k]
    return {
        "verdict": "possible_duplicate" if top else "no_similar",
        "threshold": threshold,
        "candidates": [
            {
                "id": concept.okf_id,
                "path": concept.concept_id,
                "title": concept.title,
                "score": round(score, 4),
            }
            for score, concept in top
        ],
    }


__all__ = [
    "GOVERNANCE_LEVELS",
    "ManifestItem",
    "ManifestMode",
    "code_refs_of",
    "context",
    "governance_of",
    "manifest",
    "manifest_item",
    "memory_check",
    "stale_refs",
]
```
