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

## API Documentation

````text
[module] spec

OKF v0.3 specification model.

Canonical, dependency-light representation of the v0.3 concept families:
provenance (``sources``), trust (``generated``/``verified``), lifecycle
(``status``/``superseded_by``/``stale_after``) and attested computations.

This module is the single source of truth for spec-level semantics shared by
the parser, the generator, the search engine and the validator. It deliberately
does **not** perform conformance checks (that is :mod:`okfoo.validate`); it only
models values and the consumer-side rules from OKF v0.3 §5-§7.

[class] TrustTier

Trust tier computed from current verification events (v0.3 §5.3).

[class] Source

One material a concept derives from (v0.3 §5.1).

[class] UsageWindow

Date range framing every ``usage_count`` (v0.3 §5.1).

[class] Generated

How the current content was produced (v0.3 §5.2).

[class] Verified

One verification event (v0.3 §5.2).

[class] Parameter

A typed, named hole of an Attested Computation (v0.3 §10.2).

[class] ExecutorRef

How a computation is run (v0.3 §10.2).

[class] AttesterRef

Deterministic check for a computation receipt (v0.3 §10.2).

[function] parse_actor

Split an actor into ``(scheme, id)`` or ``(producer, version)``.

Args:
    actor: Actor string written in frontmatter.

Returns:
    ``(scheme, id)`` for ``<scheme>:<id>`` forms, ``(producer, version)``
    for ``<producer>/<version>`` forms, or ``None`` when the value does
    not follow either convention.

[function] is_human_actor

Return True when ``actor`` uses the ``human:`` scheme (v0.3 §7).

[function] is_valid_actor

Return True when ``actor`` follows one of the two v0.3 actor forms.

[function] parse_timestamp

Parse a v0.3 timestamp into an aware UTC datetime.

Accepts a date-time with an explicit offset, or a bare date (interpreted
as the start of that day in UTC). YAML-native ``date``/``datetime`` values
are accepted too.

Args:
    value: Raw frontmatter value.

Returns:
    An aware datetime in UTC, or ``None`` if the value is not a valid
    v0.3 timestamp.

[class] Concept

A parsed OKF v0.3 concept.

Attributes mirror the optional frontmatter families. ``frontmatter`` keeps
the complete mapping (including extension keys) so callers can round-trip
without dropping unknown data.

[method] Concept.is_attested_computation

Return True when the concept is an ``Attested Computation``.

[method] Concept.concept_id

Return the bundle-relative concept ID (path without ``.md``).

[method] Concept.is_stale

Return staleness at the current instant, or None when unset.

[method] Concept.is_stale_at

Return staleness at ``now`` (v0.3 §5.5).

Args:
    now: Instant used for the comparison.

Returns:
    True when stale, False when fresh, None when ``stale_after`` is
    absent or malformed (malformed is never treated as fresh).

[method] Concept.trust_tier

Compute the trust tier from current verification events (§5.3).

Args:
    now: Unused; accepted for API symmetry with staleness helpers.

Returns:
    The highest trust tier granted by a current verification event.

[function] _as_str_list

Coerce a scalar-or-list frontmatter value into a tuple of strings.

[function] _parse_verified

Parse ``verified`` accepting a bare mapping as a one-item list.

[function] concept_from_frontmatter

Build a :class:`Concept` from a parsed frontmatter mapping.

Args:
    frontmatter: Parsed YAML mapping.
    body: Markdown body after the frontmatter block.
    path: Absolute path of the file, if known.
    root: Bundle root, if known.

Returns:
    A :class:`Concept`, or ``None`` when the required ``type`` key is
    absent or empty (such a file is not a concept, v0.3 §3.2).

[function] resolve_target

Resolve a link or path-field value per OKF v0.3 §6.

Args:
    value: Raw link target or path-field value.
    source_file: File containing the value, if known.
    bundle_root: Bundle root, if known.

Returns:
    ``(kind, absolute_path)`` where ``kind`` is ``"url"``, ``"in-bundle"``
    or ``"external"``; ``absolute_path`` is None for URLs. Returns None when
    the value cannot be interpreted.

[function] concept_relative_path

Return the bundle-relative POSIX path of ``path`` under ``root``.
````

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


# ---------------------------------------------------------------------------
# Actor helpers (v0.3 §7)
# ---------------------------------------------------------------------------


@beartype
def parse_actor(actor: str) -> tuple[str, str] | None:
    """Split an actor into ``(scheme, id)`` or ``(producer, version)``.

    Args:
        actor: Actor string written in frontmatter.

    Returns:
        ``(scheme, id)`` for ``<scheme>:<id>`` forms, ``(producer, version)``
        for ``<producer>/<version>`` forms, or ``None`` when the value does
        not follow either convention.
    """
    match = _ACTOR_SCHEME_RE.match(actor)
    if match:
        return match.group("scheme"), match.group("id")
    if _ACTOR_PRODUCER_RE.match(actor):
        producer, version = actor.split("/", 1)
        return producer, version
    return None


@beartype
def is_human_actor(actor: str) -> bool:
    """Return True when ``actor`` uses the ``human:`` scheme (v0.3 §7)."""
    parsed = parse_actor(actor)
    return parsed is not None and parsed[0] == HUMAN_SCHEME


@beartype
def is_valid_actor(actor: str) -> bool:
    """Return True when ``actor`` follows one of the two v0.3 actor forms."""
    return parse_actor(actor) is not None


# ---------------------------------------------------------------------------
# Timestamp helpers (v0.3 §5)
# ---------------------------------------------------------------------------


@beartype
def parse_timestamp(value: Any) -> datetime | None:
    """Parse a v0.3 timestamp into an aware UTC datetime.

    Accepts a date-time with an explicit offset, or a bare date (interpreted
    as the start of that day in UTC). YAML-native ``date``/``datetime`` values
    are accepted too.

    Args:
        value: Raw frontmatter value.

    Returns:
        An aware datetime in UTC, or ``None`` if the value is not a valid
        v0.3 timestamp.
    """
    if isinstance(value, datetime):
        return value.astimezone(UTC) if value.tzinfo else None
    if isinstance(value, date):
        return datetime(value.year, value.month, value.day, tzinfo=UTC)
    if not isinstance(value, str):
        return None
    text = value.strip()
    if not text:
        return None
    # Bare date: YYYY-MM-DD.
    try:
        parsed_date = date.fromisoformat(text)
    except ValueError:
        parsed_date = None
    if parsed_date is not None:
        return datetime(
            parsed_date.year, parsed_date.month, parsed_date.day, tzinfo=UTC
        )
    # Date-time with offset. ``fromisoformat`` accepts ``Z`` from 3.11 on.
    try:
        parsed_dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed_dt.tzinfo is None:
        return None
    return parsed_dt.astimezone(UTC)


# ---------------------------------------------------------------------------
# Concept
# ---------------------------------------------------------------------------


@dataclass
class Concept:
    """A parsed OKF v0.3 concept.

    Attributes mirror the optional frontmatter families. ``frontmatter`` keeps
    the complete mapping (including extension keys) so callers can round-trip
    without dropping unknown data.
    """

    type: str
    title: str | None = None
    description: str | None = None
    resource: str | None = None
    tags: tuple[str, ...] = ()
    sources: tuple[Source, ...] = ()
    usage_window: UsageWindow | None = None
    generated: Generated | None = None
    verified: tuple[Verified, ...] = ()
    status: str = DEFAULT_STATUS
    superseded_by: str | None = None
    stale_after: str | None = None
    # Attested computation contract (§10.2).
    runtime: str | None = None
    parameters: tuple[Parameter, ...] = ()
    computation: str | None = None
    executor: ExecutorRef | None = None
    attester: AttesterRef | None = None
    # Identity.
    okf_id: str | None = None
    # Raw data.
    frontmatter: dict[str, Any] = field(default_factory=dict)
    body: str = ""
    path: Path | None = None
    root: Path | None = None

    # -- derived helpers ---------------------------------------------------

    @property
    def is_attested_computation(self) -> bool:
        """Return True when the concept is an ``Attested Computation``."""
        return self.type.strip().lower() == "attested computation"

    @property
    def concept_id(self) -> str | None:
        """Return the bundle-relative concept ID (path without ``.md``)."""
        if self.path is None or self.root is None:
            return None
        try:
            rel = self.path.relative_to(self.root)
        except ValueError:
            return None
        return rel.with_suffix("").as_posix()

    @property
    def is_stale(self) -> bool | None:
        """Return staleness at the current instant, or None when unset."""
        return self.is_stale_at(datetime.now(UTC))

    @beartype
    def is_stale_at(self, now: datetime) -> bool | None:
        """Return staleness at ``now`` (v0.3 §5.5).

        Args:
            now: Instant used for the comparison.

        Returns:
            True when stale, False when fresh, None when ``stale_after`` is
            absent or malformed (malformed is never treated as fresh).
        """
        if not self.stale_after:
            return None
        instant = parse_timestamp(self.stale_after)
        if instant is None:
            return None
        return now >= instant

    @beartype
    def trust_tier(self, now: datetime | None = None) -> TrustTier:
        """Compute the trust tier from current verification events (§5.3).

        Args:
            now: Unused; accepted for API symmetry with staleness helpers.

        Returns:
            The highest trust tier granted by a current verification event.
        """
        del now  # trust does not depend on the read instant
        generated_at = (
            parse_timestamp(self.generated.at)
            if self.generated is not None and self.generated.at
            else None
        )
        human = False
        machine = False
        for event in self.verified:
            at = parse_timestamp(event.at)
            if at is None:
                continue
            if generated_at is not None and at < generated_at:
                continue  # not current: content changed after this check
            if is_human_actor(event.by):
                human = True
            else:
                machine = True
        if human:
            return TrustTier.HUMAN_REVIEWED
        if machine:
            return TrustTier.MACHINE_CONFIRMED
        return TrustTier.UNVERIFIED


# ---------------------------------------------------------------------------
# Construction from raw frontmatter
# ---------------------------------------------------------------------------


@beartype
def _as_str(value: Any) -> str | None:
    return value if isinstance(value, str) and value.strip() else None


@beartype
def _as_str_list(value: Any) -> tuple[str, ...]:
    """Coerce a scalar-or-list frontmatter value into a tuple of strings."""
    if value is None:
        return ()
    if isinstance(value, str):
        return (value,)
    if isinstance(value, (list, tuple)):
        return tuple(str(item) for item in value if item is not None)
    return ()


@beartype
def _parse_source_entry(raw: Any) -> Source | None:
    if not isinstance(raw, dict):
        return None
    resource = _as_str(raw.get("resource"))
    if resource is None:
        return None
    usage_count = raw.get("usage_count")
    if not isinstance(usage_count, int) or isinstance(usage_count, bool):
        usage_count = None
    return Source(
        resource=resource,
        id=_as_str(raw.get("id")),
        title=_as_str(raw.get("title")),
        author=_as_str(raw.get("author")),
        usage_count=usage_count,
        last_modified=_as_str(raw.get("last_modified")),
    )


@beartype
def _parse_verified(raw: Any) -> tuple[Verified, ...]:
    """Parse ``verified`` accepting a bare mapping as a one-item list."""
    entries: list[Any]
    if isinstance(raw, dict):
        entries = [raw]
    elif isinstance(raw, (list, tuple)):
        entries = list(raw)
    else:
        return ()
    result: list[Verified] = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        by = _as_str(entry.get("by"))
        at = _as_str(entry.get("at"))
        if by is None or at is None:
            continue
        result.append(Verified(by=by, at=at))
    return tuple(result)


@beartype
def _parse_parameters(raw: Any) -> tuple[Parameter, ...]:
    if not isinstance(raw, (list, tuple)):
        return ()
    result: list[Parameter] = []
    for entry in raw:
        if not isinstance(entry, dict):
            continue
        name = _as_str(entry.get("name"))
        param_type = _as_str(entry.get("type"))
        if name is None or param_type is None:
            continue
        result.append(
            Parameter(
                name=name,
                type=param_type,
                required=bool(entry.get("required", False)),
            )
        )
    return tuple(result)


@beartype
def concept_from_frontmatter(
    frontmatter: dict[str, Any],
    *,
    body: str = "",
    path: Path | None = None,
    root: Path | None = None,
) -> Concept | None:
    """Build a :class:`Concept` from a parsed frontmatter mapping.

    Args:
        frontmatter: Parsed YAML mapping.
        body: Markdown body after the frontmatter block.
        path: Absolute path of the file, if known.
        root: Bundle root, if known.

    Returns:
        A :class:`Concept`, or ``None`` when the required ``type`` key is
        absent or empty (such a file is not a concept, v0.3 §3.2).
    """
    concept_type = _as_str(frontmatter.get("type"))
    if concept_type is None:
        return None

    usage_window = None
    raw_window = frontmatter.get("usage_window")
    if isinstance(raw_window, dict):
        start = _as_str(raw_window.get("from"))
        end = _as_str(raw_window.get("to"))
        if start is not None and end is not None:
            usage_window = UsageWindow(from_=start, to=end)

    generated = None
    raw_generated = frontmatter.get("generated")
    if isinstance(raw_generated, dict):
        by = _as_str(raw_generated.get("by"))
        if by is not None:
            generated = Generated(by=by, at=_as_str(raw_generated.get("at")))

    executor = None
    raw_executor = frontmatter.get("executor")
    if isinstance(raw_executor, dict):
        resource = _as_str(raw_executor.get("resource"))
        if resource is not None:
            executor = ExecutorRef(
                resource=resource, receipt=_as_str_list(raw_executor.get("receipt"))
            )

    attester = None
    raw_attester = frontmatter.get("attester")
    if isinstance(raw_attester, dict):
        resource = _as_str(raw_attester.get("resource"))
        if resource is not None:
            attester = AttesterRef(resource=resource)

    raw_sources = frontmatter.get("sources")
    sources: tuple[Source, ...] = ()
    if isinstance(raw_sources, (list, tuple)):
        parsed_sources = [
            src
            for item in raw_sources
            if (src := _parse_source_entry(item)) is not None
        ]
        sources = tuple(parsed_sources)

    return Concept(
        type=concept_type,
        title=_as_str(frontmatter.get("title")),
        description=_as_str(frontmatter.get("description")),
        resource=_as_str(frontmatter.get("resource")),
        tags=_as_str_list(frontmatter.get("tags")),
        sources=sources,
        usage_window=usage_window,
        generated=generated,
        verified=_parse_verified(frontmatter.get("verified")),
        status=_as_str(frontmatter.get("status")) or DEFAULT_STATUS,
        superseded_by=_as_str(frontmatter.get("superseded_by")),
        stale_after=_as_str(frontmatter.get("stale_after")),
        runtime=_as_str(frontmatter.get("runtime")),
        parameters=_parse_parameters(frontmatter.get("parameters")),
        computation=_as_str(frontmatter.get("computation")),
        executor=executor,
        attester=attester,
        okf_id=_as_str(frontmatter.get("okf_id")),
        frontmatter=dict(frontmatter),
        body=body,
        path=path,
        root=root,
    )
```
