---
type: Source
title: spec.py
description: Source file src/okfoo/spec.py (python).
resource: /src/okfoo/spec.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /src/okfoo/spec.py
  title: src/okfoo/spec.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: b7870754158542ffad092082d3ba5eeed060d439c7734e84065e062de3387c88
okf_id: okf_bc6c6a4136a72f3bd2fd4160bc5aea08
---

# Overview

Auto-generated concept for `src/okfoo/spec.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/spec.py` |
| Bytes | 17655 |
| Lines | 572 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `TrustTier` | 49 |
| class | `Source` | 63 |
| class | `UsageWindow` | 75 |
| class | `Generated` | 83 |
| class | `Verified` | 91 |
| class | `Parameter` | 99 |
| class | `ExecutorRef` | 108 |
| class | `AttesterRef` | 116 |
| function | `parse_actor` | 128 |
| function | `is_human_actor` | 149 |
| function | `is_valid_actor` | 156 |
| function | `parse_timestamp` | 167 |
| class | `Concept` | 215 |
| method | `Concept.is_attested_computation` | 252 |
| method | `Concept.concept_id` | 257 |
| method | `Concept.is_stale` | 268 |
| method | `Concept.is_stale_at` | 273 |
| method | `Concept.trust_tier` | 291 |
| function | `_as_str` | 331 |
| function | `_as_str_list` | 336 |
| function | `_parse_source_entry` | 348 |
| function | `_parse_verified` | 368 |
| function | `_parse_parameters` | 390 |
| function | `concept_from_frontmatter` | 412 |
| function | `resolve_target` | 508 |
| function | `concept_relative_path` | 546 |

## Content

Excerpt of `src/okfoo/spec.py` (captured at generation).

```python
"""OKF v0.3 specification model.

Canonical, dependency-light representation of the v0.3 concept families:
provenance (``sources``), trust (``generated``/``verified``), lifecycle
(``status``/``superseded_by``/``stale_after``) and attested computations.

This module is the single source of truth for spec-level semantics shared by
the parser, the generator, the search engine and the validator. It deliberately
does **not** perform conformance checks (that is :mod:`okfoo.validate`); it only
models values and the consumer-side rules from OKF v0.3 §5-§7.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from enum import Enum
from pathlib import Path, PurePosixPath
from typing import Any
from urllib.parse import unquote, urlparse

from beartype import beartype

# ---------------------------------------------------------------------------
# Vocabulary (OKF v0.3)
# ---------------------------------------------------------------------------

STATUS_DRAFT = "draft"
STATUS_STABLE = "stable"
STATUS_DEPRECATED = "deprecated"
VALID_STATUSES: frozenset[str] = frozenset(
    {STATUS_DRAFT, STATUS_STABLE, STATUS_DEPRECATED}
)
DEFAULT_STATUS = STATUS_STABLE

HUMAN_SCHEME = "human"

#: Actor schemes defined by OKF v0.3 §7. Other schemes are accepted and
#: treated as non-human.
KNOWN_ACTOR_SCHEMES: frozenset[str] = frozenset({"human", "team", "process"})

_ACTOR_SCHEME_RE = re.compile(r"^(?P<scheme>[A-Za-z][A-Za-z0-9+.-]*):(?P<id>.+)$")
_ACTOR_PRODUCER_RE = re.compile(r"^[^/\s]+/[^/\s]+$")
_CONCEPT_ID_RE = re.compile(r"^okf_[0-9a-f]{32}$")
_LEGACY_ID_RE = re.compile(r"^(okf_[0-9a-f]{32})$")


class TrustTier(Enum):
    """Trust tier computed from current verification events (v0.3 §5.3)."""

    UNVERIFIED = "unverified"
    MACHINE_CONFIRMED = "machine-confirmed"
    HUMAN_REVIEWED = "human-reviewed"


# ---------------------------------------------------------------------------
# Small value objects
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Source:
    """One material a concept derives from (v0.3 §5.1)."""

    resource: str
    id: str | None = None
    title: str | None = None
    author: str | None = None
    usage_count: int | None = None
    last_modified: str | None = None


@dataclass(frozen=True)
class UsageWindow:
    """Date range framing every ``usage_count`` (v0.3 §5.1)."""

    from_: str
    to: str


@dataclass(frozen=True)
class Generated:
    """How the current content was produced (v0.3 §5.2)."""

    by: str
    at: str | None = None


@dataclass(frozen=True)
class Verified:
    """One verification event (v0.3 §5.2)."""

    by: str
    at: str


@dataclass(frozen=True)
class Parameter:
    """A typed, named hole of an Attested Computation (v0.3 §10.2)."""

    name: str
    type: str
    required: bool = False


@dataclass(frozen=True)
class ExecutorRef:
    """How a computation is run (v0.3 §10.2)."""

    resource: str
    receipt: tuple[str, ...] = ()


@dataclass(frozen=True)
class AttesterRef:
    """Deterministic check for a computation receipt (v0.3 §10.2)."""

    resource: str
```
