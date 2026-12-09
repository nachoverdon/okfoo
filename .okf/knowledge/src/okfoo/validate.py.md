---
type: Source
title: validate.py
description: Source file src/okfoo/validate.py (python).
resource: /src/okfoo/validate.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:34:08+00:00'
sources:
- id: source
  resource: /src/okfoo/validate.py
  title: src/okfoo/validate.py
  last_modified: '2026-12-09T22:34:08+00:00'
x-okfoo-source-hash: dcc22de35b45f7ce8db36ea05bc666cfcbaa60232c550f9707f9afb3eed460bf
okf_id: okf_cc4cf70de7ca785f4674cb85428a88d5
---

# Overview

Auto-generated concept for `src/okfoo/validate.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/validate.py` |
| Bytes | 56558 |
| Lines | 1697 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_is_calendar_date` | 45 |
| function | `_classify_timestamp` | 69 |
| function | `_to_utc_instant` | 92 |
| class | `Diagnostic` | 145 |
| function | `undecodable_diagnostic` | 161 |
| function | `_has_type` | 179 |
| function | `check_core_concept` | 193 |
| function | `check_core_reserved_index` | 359 |
| function | `check_core_reserved_log` | 432 |
| function | `dispatch_reserved_file` | 481 |
| function | `_resolve_type` | 536 |
| function | `_check_date_fields` | 570 |
| function | `check_profile` | 619 |
| function | `check_hygiene_unknown_fields` | 712 |
| function | `_verified_entries` | 748 |
| function | `_timestamp_keys` | 768 |
| function | `_check_s207_attested_computation` | 793 |
| function | `check_hygiene_okf_v02_shapes` | 905 |
| function | `check_hygiene_legacy_forms` | 1094 |
| function | `check_hygiene_stale_content` | 1186 |
| function | `check_hygiene_links` | 1256 |
| function | `_net_content_lines` | 1318 |
| function | `check_hygiene_structure` | 1332 |
| function | `check_hygiene_reserved` | 1393 |
| function | `validate_file` | 1436 |
| function | `run_validate` | 1603 |

## Content

Excerpt of `src/okfoo/validate.py` (captured at generation).

```python
# Adapted from okflint (https://github.com/mattdav/okflint).
# Copyright (c) 2026, Matthieu Daviaud. MIT License — see LICENSES/okflint-MIT.txt.
"""Normative validation of OKF Markdown files — exit 0 if conformant, 1 otherwise."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any, Literal

from beartype import beartype

from okfoo.cohesion import analyze_cohesion
from okfoo.manifest import (
    HygieneConfig,
    Manifest,
    ManifestError,
    ProfileConfig,
    SplitConfig,
    TypeConfig,
    load_manifest,
    okf_at_least,
)
from okfoo.scanner import (
    MarkdownLink,
    WikiLink,
    _is_excluded,
    blank_code_spans,
    build_file_index,
    extract_headers,
    extract_markdown_links,
    extract_wikilinks,
    has_frontmatter_block,
    is_dot_path,
    parse_frontmatter,
    read_markdown,
)

# ISO date pattern YYYY-MM-DD
_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _is_calendar_date(val: str) -> bool:
    """Return True if a YYYY-MM-DD string is a real calendar day.

    Args:
        val: String already matching ``_ISO_DATE_RE``.

    Returns:
        False for impossible dates such as ``2026-02-30``.
    """
    try:
        date.fromisoformat(val)
    except ValueError:
        return False
    return True


# ISO 8601 datetime (OKF v0.2 §5, as amended by OKF PR #6): date and time
# separated by `T` or a space, with an optional offset (group 2). Date-only
# strings do not match. The offset is mandatory for a conformant value.
_ISO_DATETIME_RE = re.compile(
    r"^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})?$"
)


def _classify_timestamp(val: str) -> Literal["datetime", "naive", "date", "invalid"]:
    """Classify a frontmatter timestamp value as written.

    Args:
        val: Timestamp string.

    Returns:
        ``"datetime"`` for an ISO 8601 date-time with an explicit offset,
        ``"naive"`` for one without offset, ``"date"`` for a bare calendar
        date, ``"invalid"`` for anything else (including impossible dates).
    """
    if _ISO_DATE_RE.match(val):
        return "date" if _is_calendar_date(val) else "invalid"
    match = _ISO_DATETIME_RE.match(val)
    if match is None:
        return "invalid"
    try:
        datetime.fromisoformat(val)
    except ValueError:
        return "invalid"
    return "datetime" if match.group(2) else "naive"


def _to_utc_instant(val: str) -> datetime | None:
    """Convert a bare date or offset date-time to a UTC instant.

    Args:
        val: Timestamp string.

    Returns:
        The instant in UTC (a bare date is the start of that day), or None
        for any other form.
    """
    kind = _classify_timestamp(val)
    if kind == "date":
        return datetime.fromisoformat(val).replace(tzinfo=UTC)
    if kind == "datetime":
        return datetime.fromisoformat(val).astimezone(UTC)
    return None


# Actor convention (SPEC-002 §4): `<producer>/<version>`, `human:<id>`, or
# `process:<id>`. Existence of the designated identity is never verified.
_ACTOR_RE = re.compile(r"^(?:human:\S+|process:\S+|[^\s/:]+/[^\s/:]+)$")

# Actor convention from OKF v0.3 §7: `<producer>/<version>`, or any
# `<scheme>:<id>` (`human:`, `team:`, `process:` are defined; consumers MUST
# accept other schemes).
_ACTOR_V03_RE = re.compile(r"^(?:[A-Za-z][A-Za-z0-9+.-]*:\S+|[^\s/:]+/[^\s/:]+)$")

# SPEC-002 §5.4's default `status` vocabulary (a SHOULD, not among §11's three
# MUSTs) — overridden by a profile's `status_values` for the concept's type.
```
