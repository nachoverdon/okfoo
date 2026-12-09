---
type: Source
title: manifest.py
description: Source file src/okfoo/manifest.py (python).
resource: /src/okfoo/manifest.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:34:08+00:00'
sources:
- id: source
  resource: /src/okfoo/manifest.py
  title: src/okfoo/manifest.py
  last_modified: '2026-12-09T22:34:08+00:00'
x-okfoo-source-hash: 6adba0bf7fab253e03db88cb0f2c41cdb60922d19d93774be1c900be8bb58cc0
okf_id: okf_0c7e264f23866fc1f562abcb55a91de2
---

# Overview

Auto-generated concept for `src/okfoo/manifest.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/manifest.py` |
| Bytes | 15683 |
| Lines | 493 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `ManifestError` | 16 |
| class | `TypeConfig` | 21 |
| class | `ProfileConfig` | 31 |
| class | `SplitConfig` | 39 |
| class | `HygieneConfig` | 52 |
| class | `RootConfig` | 67 |
| class | `BaseConfig` | 75 |
| class | `Manifest` | 85 |
| method | `Manifest.resolved_okf_version` | 94 |
| function | `_version_tuple` | 99 |
| function | `okf_at_least` | 112 |
| function | `_coerce_level` | 159 |
| function | `_parse_type_config` | 187 |
| function | `_parse_profile` | 253 |
| function | `_parse_split_config` | 289 |
| function | `_parse_hygiene` | 342 |
| function | `load_manifest` | 374 |

## Content

Excerpt of `src/okfoo/manifest.py` (captured at generation).

```python
# Adapted from okflint (https://github.com/mattdav/okflint).
# Copyright (c) 2026, Matthieu Daviaud. MIT License — see LICENSES/okflint-MIT.txt.
"""OKF manifest loading and validation."""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, cast

import yaml
from beartype import beartype


class ManifestError(Exception):
    """Invalid or unreadable OKF manifest."""


@dataclass
class TypeConfig:
    """Configuration of a concept type declared in the profile."""

    required: list[str]
    optional: list[str]
    controlled_values: dict[str, list[str]]
    aliases: list[str]


@dataclass
class ProfileConfig:
    """Profile configuration of the documentary base."""

    types: dict[str, TypeConfig]
    date_fields: list[str]


@dataclass
class SplitConfig:
    """Gate configuration for the S202 semantic cohesion check."""

    min_lines: int
    exempt_types: frozenset[str]
    exempt_paths: list[str]
    # Cosine similarity threshold for cohesion clustering. 0.15 default locked
    # via the STEP 1 tau-sweep calibration (0.13-0.22 range on representative
    # memos); manifest-overridable per base.
    tau: float = 0.15


@dataclass
class HygieneConfig:
    """Configuration of hygiene checks (opt-in)."""

    broken_links: Literal["off", "warn", "error"]
    split_candidates: Literal["off", "warn", "error"]
    reserved_files: Literal["off", "warn", "error"]
    unknown_fields: Literal["off", "warn", "error"]
    okf_v02_shapes: Literal["off", "warn", "error"]
    legacy_forms: Literal["off", "warn", "error"]
    stale_content: Literal["off", "warn", "error"]
    untyped_markdown: Literal["off", "warn", "error"]
    split: SplitConfig


@dataclass
class RootConfig:
    """Configuration of a single root in the documentary base."""

    path: Path
    exclude_patterns: list[str]


@dataclass
class BaseConfig:
    """Documentary base configuration."""

    name: str
    roots: list[RootConfig]
    reserved_files: dict[str, str]
    external_refs: set[str]


@dataclass
class Manifest:
    """Loaded and validated OKF manifest."""

    okf_version: str | None
    base: BaseConfig
    profile: ProfileConfig | None
    hygiene: HygieneConfig | None

    @property
    def resolved_okf_version(self) -> str:
        """Effective OKF version: declared value, or "0.2" if unset."""
        return self.okf_version or "0.2"


def _version_tuple(version: str) -> tuple[int, ...]:
    """Split a `<major>.<minor>` OKF version into integers.

    Args:
        version: Version string such as ``"0.2"`` or ``"0.10"``.

    Returns:
        The numeric components, e.g. ``(0, 2)``.
    """
    return tuple(int(part) for part in version.split("."))


@beartype
def okf_at_least(version: str | None, minimum: str) -> bool:
    """Return True if an OKF version is at or after a minimum version.

    Versions are compared as numbers, not strings, so ``"0.10"`` comes after
    ``"0.9"``. Rules introduced by a revision switch on with this helper, so
    later revisions keep them (an exact ``== "0.2"`` test would silently turn
    them off on 0.3).

    Args:
```
