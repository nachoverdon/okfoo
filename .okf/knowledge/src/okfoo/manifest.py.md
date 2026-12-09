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
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /src/okfoo/manifest.py
  title: src/okfoo/manifest.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: c0afa6a93f925c34165d1d84a7d389cd9980e8696e7b1e08901bca321f60f2c7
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
| Bytes | 15536 |
| Lines | 491 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `ManifestError` | 14 |
| class | `TypeConfig` | 19 |
| class | `ProfileConfig` | 29 |
| class | `SplitConfig` | 37 |
| class | `HygieneConfig` | 50 |
| class | `RootConfig` | 65 |
| class | `BaseConfig` | 73 |
| class | `Manifest` | 83 |
| method | `Manifest.resolved_okf_version` | 92 |
| function | `_version_tuple` | 97 |
| function | `okf_at_least` | 110 |
| function | `_coerce_level` | 157 |
| function | `_parse_type_config` | 185 |
| function | `_parse_profile` | 251 |
| function | `_parse_split_config` | 287 |
| function | `_parse_hygiene` | 340 |
| function | `load_manifest` | 372 |

## Content

Excerpt of `src/okfoo/manifest.py` (captured at generation).

```python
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
        version: Version to test, or None (no declared version).
        minimum: Lowest version for which the result is True.
```
