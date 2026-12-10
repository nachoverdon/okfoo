---
type: Source
title: test_properties.py
description: Source file tests/test_properties.py (python).
resource: /tests/test_properties.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T16:11:25+00:00'
sources:
- id: source
  resource: /tests/test_properties.py
  title: tests/test_properties.py
  last_modified: '2026-12-10T16:11:25+00:00'
x-okfoo-source-hash: 45a7ad677e5d3ae29b76c6421ca7204898c9120f977006a21c34984a5c1588c5
---

# Overview

Auto-generated concept for `tests/test_properties.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_properties.py` |
| Bytes | 2742 |
| Lines | 86 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `test_parse_timestamp_roundtrips_aware_datetimes` | 34 |
| function | `test_parse_timestamp_roundtrips_bare_dates` | 41 |
| function | `test_slugify_always_produces_a_safe_slug` | 48 |
| function | `test_concept_roundtrip_preserves_title_body_and_extension_keys` | 66 |
| function | `test_actor_roundtrip` | 84 |

## API Documentation

````text
[module] test_properties

Property-based coverage for parser and spec invariants.
````

## Content

Excerpt of `tests/test_properties.py` (captured at generation).

```python
"""Property-based coverage for parser and spec invariants."""

from __future__ import annotations

import re
from datetime import UTC, date, datetime, timedelta, timezone
from pathlib import Path

from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from okfoo.capture import slugify
from okfoo.parser import new_concept, parse_concept, serialize_concept
from okfoo.spec import parse_actor, parse_timestamp

SAFE_SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
PRINTABLE = st.characters(blacklist_categories=("Cc", "Cs", "Zl", "Zp"))
TIMEZONES = st.builds(
    timezone,
    st.integers(min_value=-12 * 60, max_value=14 * 60).map(
        lambda minutes: timedelta(minutes=minutes)
    ),
)


@settings(max_examples=50)
@given(
    st.datetimes(
        min_value=datetime(1970, 1, 1),
        max_value=datetime(2100, 1, 1),
        timezones=TIMEZONES,
    )
)
def test_parse_timestamp_roundtrips_aware_datetimes(value: datetime) -> None:
    parsed = parse_timestamp(value.isoformat())
    assert parsed == value.astimezone(UTC)


@settings(max_examples=50)
@given(st.dates(min_value=date(1, 1, 1), max_value=date(9999, 12, 31)))
def test_parse_timestamp_roundtrips_bare_dates(value: date) -> None:
    parsed = parse_timestamp(value.isoformat())
    assert parsed == datetime(value.year, value.month, value.day, tzinfo=UTC)


@settings(max_examples=100)
@given(st.text())
def test_slugify_always_produces_a_safe_slug(value: str) -> None:
    slug = slugify(value)
    assert 1 <= len(slug) <= 64
    assert SAFE_SLUG.fullmatch(slug)


@settings(
    max_examples=50,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)
@given(
    st.text(alphabet=PRINTABLE, min_size=1, max_size=120).filter(
        lambda value: value.strip()
    ),
    st.text(alphabet=PRINTABLE, max_size=500).filter(
        lambda value: value.strip() and "\r" not in value
    ),
)
def test_concept_roundtrip_preserves_title_body_and_extension_keys(
    tmp_path: Path, title: str, body: str
) -> None:
    concept = new_concept(concept_type="Note", title=title, body=body)
    concept.frontmatter["x-property"] = {"owner": "hypothesis"}
    path = tmp_path / "concept.md"
    path.write_text(serialize_concept(concept), encoding="utf-8")

    parsed = parse_concept(path)
    assert parsed is not None
    assert parsed.type == "Note"
    assert parsed.title == title
    assert parsed.body.strip() == body.strip()
    assert parsed.frontmatter["x-property"] == {"owner": "hypothesis"}


@settings(max_examples=50)
@given(st.text(alphabet="abcXYZ012_.-", min_size=1, max_size=40))
def test_actor_roundtrip(value: str) -> None:
    actor = f"human:{value}"
    assert parse_actor(actor) == ("human", value)
```
