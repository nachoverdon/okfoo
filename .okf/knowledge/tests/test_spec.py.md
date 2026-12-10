---
type: Source
title: test_spec.py
description: Source file tests/test_spec.py (python).
resource: /tests/test_spec.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /tests/test_spec.py
  title: tests/test_spec.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: 101ff342e0ceea28346b2cd6425ec65a3284d89cd1f9077b0823f74f7de8dfea
okf_id: okf_0622967cccd14d1170467b8b09b7f210
---

# Overview

Auto-generated concept for `tests/test_spec.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_spec.py` |
| Bytes | 4232 |
| Lines | 132 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `test_parse_actor_forms` | 19 |
| function | `test_human_actor_detection` | 29 |
| function | `test_parse_timestamp_accepts_date_and_datetime` | 37 |
| function | `test_trust_tier_only_counts_current_events` | 46 |
| function | `test_trust_tier_human_reviewed` | 61 |
| function | `test_staleness` | 73 |
| function | `test_verified_bare_mapping_is_one_event` | 83 |
| function | `test_source_requires_resource` | 91 |
| function | `test_resolve_target_relative_and_root` | 106 |
| function | `test_concept_id_bundle_relative` | 127 |

## API Documentation

````text
[module] test_spec

Tests for the OKF v0.3 spec model.
````

## Content

Excerpt of `tests/test_spec.py` (captured at generation).

```python
"""Tests for the OKF v0.3 spec model."""

from __future__ import annotations

from datetime import UTC, datetime

from okfoo.spec import (
    Concept,
    TrustTier,
    concept_from_frontmatter,
    is_human_actor,
    is_valid_actor,
    parse_actor,
    parse_timestamp,
    resolve_target,
)


def test_parse_actor_forms() -> None:
    assert parse_actor("human:alice") == ("human", "alice")
    assert parse_actor("team:finance") == ("team", "finance")
    assert parse_actor("reference_agent/gemini-2.5-pro") == (
        "reference_agent",
        "gemini-2.5-pro",
    )
    assert parse_actor("not an actor") is None


def test_human_actor_detection() -> None:
    assert is_human_actor("human:alice")
    assert not is_human_actor("team:finance")
    assert not is_human_actor("process:nightly")
    assert is_valid_actor("process:nightly")
    assert not is_valid_actor("nonsense")


def test_parse_timestamp_accepts_date_and_datetime() -> None:
    assert parse_timestamp("2026-06-30") == datetime(2026, 6, 30, tzinfo=UTC)
    assert parse_timestamp("2026-06-30T14:00:00Z") == datetime(
        2026, 6, 30, 14, tzinfo=UTC
    )
    assert parse_timestamp("2026-06-30T14:00:00") is None  # no offset
    assert parse_timestamp("not-a-date") is None


def test_trust_tier_only_counts_current_events() -> None:
    concept = concept_from_frontmatter(
        {
            "type": "Note",
            "generated": {"by": "agent/v1", "at": "2026-06-20T00:00:00Z"},
            "verified": [
                {"by": "human:alice", "at": "2026-06-19T00:00:00Z"},  # before change
                {"by": "process:nightly", "at": "2026-06-21T00:00:00Z"},
            ],
        }
    )
    assert concept is not None
    assert concept.trust_tier() == TrustTier.MACHINE_CONFIRMED


def test_trust_tier_human_reviewed() -> None:
    concept = concept_from_frontmatter(
        {
            "type": "Note",
            "generated": {"by": "agent/v1", "at": "2026-06-20T00:00:00Z"},
            "verified": [{"by": "human:alice", "at": "2026-06-21T00:00:00Z"}],
        }
    )
    assert concept is not None
    assert concept.trust_tier() == TrustTier.HUMAN_REVIEWED


def test_staleness() -> None:
    concept = concept_from_frontmatter(
        {"type": "Note", "stale_after": "2026-06-30T00:00:00Z"}
    )
    assert concept is not None
    assert concept.is_stale_at(datetime(2026, 7, 1, tzinfo=UTC)) is True
    assert concept.is_stale_at(datetime(2026, 6, 1, tzinfo=UTC)) is False
    assert concept.is_stale_at(datetime(2026, 6, 1, tzinfo=UTC)) is False


def test_verified_bare_mapping_is_one_event() -> None:
    concept = concept_from_frontmatter(
        {"type": "Note", "verified": {"by": "human:alice", "at": "2026-06-21"}}
    )
    assert concept is not None
    assert len(concept.verified) == 1


def test_source_requires_resource() -> None:
    concept = concept_from_frontmatter(
        {
            "type": "Note",
            "sources": [
                {"id": "ok", "resource": "https://example.com"},
                {"id": "missing"},
            ],
        }
    )
    assert concept is not None
    assert len(concept.sources) == 1
    assert concept.sources[0].resource == "https://example.com"


def test_resolve_target_relative_and_root(tmp_path) -> None:
    root = tmp_path
    source = root / "sub" / "a.md"
    source.parent.mkdir()
    source.write_text("x", encoding="utf-8")

    kind, path = resolve_target("b.md", source_file=source, bundle_root=root)  # type: ignore[misc]
    assert kind == "in-bundle"
    assert path == (source.parent / "b.md").resolve()

    kind, path = resolve_target("/b.md", source_file=source, bundle_root=root)  # type: ignore[misc]
    assert kind == "in-bundle"
    assert path == (root / "b.md").resolve()

    kind, path = resolve_target(
        "https://example.com", source_file=source, bundle_root=root
    )  # type: ignore[misc]
    assert kind == "url"
    assert path is None


def test_concept_id_bundle_relative(tmp_path) -> None:
    path = tmp_path / "sub" / "note.md"
    path.parent.mkdir()
    path.write_text("x", encoding="utf-8")
    concept = Concept(type="Note", path=path, root=tmp_path)
    assert concept.concept_id == "sub/note"
```
