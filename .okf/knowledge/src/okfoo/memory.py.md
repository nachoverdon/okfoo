---
type: Source
title: memory.py
description: Source file src/okfoo/memory.py (python).
resource: /src/okfoo/memory.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /src/okfoo/memory.py
  title: src/okfoo/memory.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: 907d79f4e0a0c5594915de733e5e701a618ef4cd96f3cec4517291c7eb091c92
okf_id: okf_b9b20a7d0c134242d5c6df34cc0aa2e2
---

# Overview

Auto-generated concept for `src/okfoo/memory.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/memory.py` |
| Bytes | 7161 |
| Lines | 223 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `MemoryError_` | 34 |
| class | `MemoryView` | 39 |
| function | `_state_of` | 51 |
| function | `_relation_of` | 59 |
| function | `_confidence_of` | 76 |
| function | `build_view` | 84 |
| function | `view_memories` | 99 |
| function | `_is_durable` | 131 |
| function | `review_queue` | 139 |
| function | `review` | 154 |

## API Documentation

````text
[module] memory

Temporal memory and review workflow (ported from okf).

Durable notes/events/feedback may carry ``memory_state``, ``memory_confidence``,
``memory_relation`` and ``memory_review`` extension fields. Currentness is a
deterministic projection over stable ``okf_id`` edges — there is no graph
database or second index.

Relations:

* ``updates`` — the new memory supersedes an earlier one (which becomes history).
* ``extends`` — the new memory enriches another while both stay current.

States: ``proposed`` → ``active`` (approve) or ``declined`` (decline); ``undo``
returns a proposal to ``proposed``. Decline is reversible and Git-auditable.

[class] MemoryError_

Raised for invalid memory transitions.

[class] MemoryView

A concept projected into the temporal memory view.

[function] build_view

Project one concept into a :class:`MemoryView`.

[function] view_memories

Project concepts into a temporal view.

Args:
    concepts: Concepts to project.
    view: ``current`` hides historical/proposed/declined durable memories;
        ``all`` returns everything with annotations; ``history`` returns
        the ordered update chain (callers usually narrow first).

Returns:
    Projected views, keeping only durable-memory concepts when temporal
    fields are present.

[function] review_queue

Return proposed memories, confidence-descending then oldest-first.

[function] review

Apply an approve/decline/undo transition with compare-and-set.

Args:
    path: Concept file to mutate.
    action: Transition to apply.
    expected_state: When set, the current state must match or a
        :class:`MemoryError_` is raised (stale caller protection).
    bundle: Bundle root for parsing.

Returns:
    The updated concept.
````

## Content

Excerpt of `src/okfoo/memory.py` (captured at generation).

```python
"""Temporal memory and review workflow (ported from okf).

Durable notes/events/feedback may carry ``memory_state``, ``memory_confidence``,
``memory_relation`` and ``memory_review`` extension fields. Currentness is a
deterministic projection over stable ``okf_id`` edges — there is no graph
database or second index.

Relations:

* ``updates`` — the new memory supersedes an earlier one (which becomes history).
* ``extends`` — the new memory enriches another while both stay current.

States: ``proposed`` → ``active`` (approve) or ``declined`` (decline); ``undo``
returns a proposal to ``proposed``. Decline is reversible and Git-auditable.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

from beartype import beartype

from okfoo.parser import parse_concept, write_concept
from okfoo.spec import Concept

MemoryState = Literal["proposed", "active", "declined", "historical"]
RelationKind = Literal["updates", "extends"]
DURABLE_TYPES: frozenset[str] = frozenset({"note", "event", "feedback"})


class MemoryError_(ValueError):
    """Raised for invalid memory transitions."""


@dataclass(frozen=True)
class MemoryView:
    """A concept projected into the temporal memory view."""

    concept: Concept
    state: MemoryState
    confidence: float | None
    relation: RelationKind | None
    targets: tuple[str, ...]
    current: bool


@beartype
def _state_of(concept: Concept) -> MemoryState:
    raw = concept.frontmatter.get("memory_state")
    if raw in {"proposed", "active", "declined", "historical"}:
        return raw  # type: ignore[return-value]
    return "active"


@beartype
def _relation_of(concept: Concept) -> tuple[RelationKind | None, tuple[str, ...]]:
    raw = concept.frontmatter.get("memory_relation")
    if not isinstance(raw, dict):
        return None, ()
    kind = raw.get("kind")
    targets = raw.get("targets")
    target_tuple: tuple[str, ...] = ()
    if isinstance(targets, str):
        target_tuple = (targets,)
    elif isinstance(targets, (list, tuple)):
        target_tuple = tuple(str(t) for t in targets)
    if kind in {"updates", "extends"}:
        return kind, target_tuple  # type: ignore[return-value]
    return None, target_tuple


@beartype
def _confidence_of(concept: Concept) -> float | None:
    raw = concept.frontmatter.get("memory_confidence")
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        return float(raw)
    return None


@beartype
def build_view(concept: Concept) -> MemoryView:
    """Project one concept into a :class:`MemoryView`."""
    kind, targets = _relation_of(concept)
    state = _state_of(concept)
    return MemoryView(
        concept=concept,
        state=state,
        confidence=_confidence_of(concept),
        relation=kind,
        targets=targets,
        current=state == "active",
    )


@beartype
def view_memories(
    concepts: list[Concept], *, view: Literal["current", "all", "history"] = "current"
) -> list[MemoryView]:
    """Project concepts into a temporal view.

    Args:
        concepts: Concepts to project.
        view: ``current`` hides historical/proposed/declined durable memories;
            ``all`` returns everything with annotations; ``history`` returns
            the ordered update chain (callers usually narrow first).

    Returns:
        Projected views, keeping only durable-memory concepts when temporal
        fields are present.
    """
    views = [build_view(c) for c in concepts if _is_durable(c)]
    if view == "current":
        superseded: set[str] = set()
        for item in views:
            if item.relation == "updates":
                superseded.update(item.targets)
        return [
            item
            for item in views
            if item.current and (item.concept.okf_id not in superseded)
        ]
    if view == "history":
        return [item for item in views if item.state in {"historical", "declined"}]
    return views


@beartype
def _is_durable(concept: Concept) -> bool:
    return concept.type.strip().lower() in DURABLE_TYPES or any(
        key in concept.frontmatter
        for key in ("memory_state", "memory_relation", "memory_confidence")
    )


@beartype
def review_queue(concepts: list[Concept]) -> list[MemoryView]:
    """Return proposed memories, confidence-descending then oldest-first."""
    views = [v for v in (build_view(c) for c in concepts) if v.state == "proposed"]

    def sort_key(view: MemoryView) -> tuple[float, str, str]:
        return (
            -(view.confidence if view.confidence is not None else -1.0),
            str(view.concept.path or ""),
            view.concept.okf_id or "",
        )

    return sorted(views, key=sort_key)


@beartype
def review(
    path: Path,
    *,
    action: Literal["approve", "decline", "undo"],
    expected_state: MemoryState | None = None,
    bundle: Path | None = None,
) -> Concept:
    """Apply an approve/decline/undo transition with compare-and-set.

    Args:
        path: Concept file to mutate.
        action: Transition to apply.
        expected_state: When set, the current state must match or a
            :class:`MemoryError_` is raised (stale caller protection).
        bundle: Bundle root for parsing.

    Returns:
        The updated concept.
    """
    concept = parse_concept(path, root=bundle)
    if concept is None:
        raise MemoryError_(f"{path}: not a concept")
    current = _state_of(concept)
    if expected_state is not None and current != expected_state:
        raise MemoryError_(
            f"{path}: memory_state_conflict (expected {expected_state}, got {current})"
        )

    now = datetime.now(UTC).replace(microsecond=0).isoformat()
    if action == "approve":
        if current not in {"proposed", "declined"}:
            raise MemoryError_(f"{path}: cannot approve from {current}")
        concept.frontmatter["memory_state"] = "active"
    elif action == "decline":
        if current != "proposed":
            raise MemoryError_(f"{path}: cannot decline from {current}")
        concept.frontmatter["memory_state"] = "declined"
        concept.frontmatter.setdefault(
            "x-okfoo-original-confidence", _confidence_of(concept)
        )
    elif action == "undo":
        if current not in {"active", "declined"}:
            raise MemoryError_(f"{path}: cannot undo from {current}")
        concept.frontmatter["memory_state"] = "proposed"
        original = concept.frontmatter.pop("x-okfoo-original-confidence", None)
        if original is not None:
            concept.frontmatter["memory_confidence"] = original
    else:  # pragma: no cover - exhaustive literal
        raise MemoryError_(f"unknown action {action}")

    concept.frontmatter["memory_review"] = {
        "action": action,
        "at": now,
        "actor": "okfoo/review",
    }
    write_concept(concept, path)
    return concept


__all__ = [
    "DURABLE_TYPES",
    "MemoryError_",
    "MemoryState",
    "MemoryView",
    "RelationKind",
    "build_view",
    "review",
    "review_queue",
    "view_memories",
]
```
