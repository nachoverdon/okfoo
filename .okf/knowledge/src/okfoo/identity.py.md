---
type: Source
title: identity.py
description: Source file src/okfoo/identity.py (python).
resource: /src/okfoo/identity.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /src/okfoo/identity.py
  title: src/okfoo/identity.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: 0674ba7bb449176a5c91386c12882fc9ca355ff140f3c0a30f12b027bb045327
okf_id: okf_117bbd2e1903fb309af3eecd1ef5f941
---

# Overview

Auto-generated concept for `src/okfoo/identity.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/identity.py` |
| Bytes | 4186 |
| Lines | 148 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `IdentityError` | 24 |
| function | `is_valid_id` | 29 |
| function | `derive_id` | 35 |
| class | `EnsureReport` | 54 |
| function | `ensure_ids` | 63 |
| function | `resolve_ref` | 119 |

## API Documentation

````text
[module] identity

Stable concept identity (ported from okf).

Concepts may carry an optional ``okf_id`` matching ``okf_[0-9a-f]{32}``.
Legacy concepts without one remain valid; IDs are only added by an explicit,
deterministic migration (never silently).

[class] IdentityError

Raised for duplicate or invalid concept IDs.

[function] is_valid_id

Return True when ``value`` is a canonical OKF concept ID.

[function] derive_id

Derive a deterministic, path-independent ID for a concept.

The ID is the first 128 bits of ``SHA-256(type \0 concept_id)``. It is
stable across renames because it keys on the authored identity when one is
present, and on the concept ID otherwise.

Args:
    concept: Concept to derive an ID for.

Returns:
    An ``okf_``-prefixed 32-hex-character ID.

[class] EnsureReport

Outcome of an ``ensure_ids`` run.

[function] ensure_ids

Assign deterministic ``okf_id`` values to concepts that lack one.

Args:
    bundle: Bundle root.
    apply: Write changes to disk. When False this is a dry run.
    dry_run: Deprecated alias; ``True`` forces a dry run.

Returns:
    An :class:`EnsureReport` listing planned, applied, and conflicting IDs.

Raises:
    IdentityError: If two concepts share an ID or an existing ID is invalid.

[function] resolve_ref

Resolve ``okf://concept/<id>`` or a bare ID to a concept path.

Args:
    bundle: Bundle root.
    ref: Stable reference.

Returns:
    The matching file path, or None when no concept carries the ID.
````

## Content

Excerpt of `src/okfoo/identity.py` (captured at generation).

```python
"""Stable concept identity (ported from okf).

Concepts may carry an optional ``okf_id`` matching ``okf_[0-9a-f]{32}``.
Legacy concepts without one remain valid; IDs are only added by an explicit,
deterministic migration (never silently).
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

from beartype import beartype

from okfoo.parser import parse_concept, write_concept
from okfoo.spec import Concept

ID_RE = re.compile(r"^okf_[0-9a-f]{32}$")
URI_PREFIX = "okf://concept/"


class IdentityError(ValueError):
    """Raised for duplicate or invalid concept IDs."""


@beartype
def is_valid_id(value: str) -> bool:
    """Return True when ``value`` is a canonical OKF concept ID."""
    return ID_RE.match(value) is not None


@beartype
def derive_id(concept: Concept) -> str:
    """Derive a deterministic, path-independent ID for a concept.

    The ID is the first 128 bits of ``SHA-256(type \\0 concept_id)``. It is
    stable across renames because it keys on the authored identity when one is
    present, and on the concept ID otherwise.

    Args:
        concept: Concept to derive an ID for.

    Returns:
        An ``okf_``-prefixed 32-hex-character ID.
    """
    identity = concept.concept_id or concept.title or concept.type
    digest = hashlib.sha256(f"{concept.type}\0{identity}".encode()).hexdigest()
    return f"okf_{digest[:32]}"


@dataclass
class EnsureReport:
    """Outcome of an ``ensure_ids`` run."""

    planned: dict[Path, str]
    applied: list[Path]
    conflicts: list[str]


@beartype
def ensure_ids(
    bundle: Path, *, apply: bool = False, dry_run: bool | None = None
) -> EnsureReport:
    """Assign deterministic ``okf_id`` values to concepts that lack one.

    Args:
        bundle: Bundle root.
        apply: Write changes to disk. When False this is a dry run.
        dry_run: Deprecated alias; ``True`` forces a dry run.

    Returns:
        An :class:`EnsureReport` listing planned, applied, and conflicting IDs.

    Raises:
        IdentityError: If two concepts share an ID or an existing ID is invalid.
    """
    if dry_run:
        apply = False
    bundle = bundle.resolve()
    planned: dict[Path, str] = {}
    applied: list[Path] = []
    conflicts: list[str] = []
    seen: dict[str, Path] = {}

    for path in sorted(bundle.rglob("*.md")):
        concept = parse_concept(path, root=bundle)
        if concept is None:
            continue
        current = concept.okf_id
        if current is not None:
            if not is_valid_id(current):
                conflicts.append(f"{path}: invalid okf_id {current!r}")
            elif current in seen:
                conflicts.append(
                    f"{path}: duplicate okf_id {current} (also {seen[current]})"
                )
            else:
                seen[current] = path
            continue
        new_id = derive_id(concept)
        while new_id in seen:
            new_id = hashlib.sha256(new_id.encode("utf-8")).hexdigest()[:32]
            new_id = f"okf_{new_id}"
        seen[new_id] = path
        planned[path] = new_id
        if apply:
            concept.frontmatter["okf_id"] = new_id
            write_concept(concept, path)
            applied.append(path)

    if conflicts:
        raise IdentityError("; ".join(conflicts))
    return EnsureReport(planned=planned, applied=applied, conflicts=conflicts)


@beartype
def resolve_ref(bundle: Path, ref: str) -> Path | None:
    """Resolve ``okf://concept/<id>`` or a bare ID to a concept path.

    Args:
        bundle: Bundle root.
        ref: Stable reference.

    Returns:
        The matching file path, or None when no concept carries the ID.
    """
    value = ref.removeprefix(URI_PREFIX)
    if not is_valid_id(value):
        return None
    for path in sorted(bundle.rglob("*.md")):
        concept = parse_concept(path, root=bundle)
        if concept is not None and concept.okf_id == value:
            return path
    return None


__all__ = [
    "EnsureReport",
    "ID_RE",
    "IdentityError",
    "URI_PREFIX",
    "derive_id",
    "ensure_ids",
    "is_valid_id",
    "resolve_ref",
]
```
