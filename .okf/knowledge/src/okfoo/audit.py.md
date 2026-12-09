---
type: Source
title: audit.py
description: Source file src/okfoo/audit.py (python).
resource: /src/okfoo/audit.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:34:08+00:00'
sources:
- id: source
  resource: /src/okfoo/audit.py
  title: src/okfoo/audit.py
  last_modified: '2026-12-09T22:34:08+00:00'
x-okfoo-source-hash: 49cdb01775740116a68818777b4aea7ada15ff192b90f2848eeb1c6a095366ce
okf_id: okf_b198fd7a4f07b8ccac74e6f06ab35938
---

# Overview

Auto-generated concept for `src/okfoo/audit.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/audit.py` |
| Bytes | 13164 |
| Lines | 359 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `AuditError` | 41 |
| class | `FileReport` | 46 |
| function | `get_okf_status` | 63 |
| function | `analyze_file` | 80 |
| function | `compute_stats` | 149 |
| function | `run_audit` | 208 |

## Content

Excerpt of `src/okfoo/audit.py` (captured at generation).

```python
# Adapted from okflint (https://github.com/mattdav/okflint).
# Copyright (c) 2026, Matthieu Daviaud. MIT License — see LICENSES/okflint-MIT.txt.
"""OKF bundle audit — inventory and conformance diagnostic."""

from __future__ import annotations

import dataclasses
import datetime
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from beartype import beartype

from okfoo.manifest import Manifest, RootConfig, okf_at_least
from okfoo.scanner import (
    MarkdownLink,
    WikiLink,
    _is_excluded,
    blank_code_spans,
    build_file_index,
    extract_markdown_links,
    extract_wikilinks,
    is_dot_path,
    parse_frontmatter,
    read_markdown,
)
from okfoo.validate import (
    DEFAULT_RESERVED_FILES,
    Diagnostic,
    check_core_concept,
    dispatch_reserved_file,
    undecodable_diagnostic,
    validate_file,
)

OkfStatus = Literal["conformant", "partial", "non_conformant"]


class AuditError(Exception):
    """Audit cannot be run under the given --bundle/--manifest configuration."""


@dataclass
class FileReport:
    """Analysis report for a .md file in the bundle."""

    path: str
    depth: int
    lines: int
    chars: int
    is_reserved: bool
    okf_status: OkfStatus
    frontmatter: dict[str, Any] | None
    wikilinks: list[WikiLink]
    markdown_links: list[MarkdownLink]
    split_candidate: bool
    diagnostics: list[Diagnostic] = dataclasses.field(default_factory=list)


@beartype
def get_okf_status(frontmatter: dict[str, Any] | None) -> OkfStatus:
    """Determine the OKF status of a concept from its frontmatter.

    Args:
        frontmatter: Parsed frontmatter, or None if absent.

    Returns:
        'conformant' | 'partial' | 'non_conformant'
    """
    if frontmatter is None:
        return "non_conformant"
    if frontmatter.get("type"):
        return "conformant"
    return "partial"


@beartype
def analyze_file(
    file_path: Path,
    bundle_path: Path,
    vault_index: dict[str, list[str]],
    reserved_files: dict[str, str],
    other_roots: list[Path] | None = None,
) -> FileReport:
    """Full analysis of a .md file in the bundle.

    Args:
        file_path: Absolute path of the file.
        bundle_path: Bundle root owning the file.
        vault_index: Vault index for wikilink resolution.
        reserved_files: Mapping with "index"/"log" keys to their configured
            filename — ``manifest.base.reserved_files`` when a manifest is
            loaded, ``DEFAULT_RESERVED_FILES`` otherwise. Same authority as
            used by diagnostics computation in ``run_audit``, so labelling
            and diagnostics never disagree on what counts as reserved.
        other_roots: Remaining roots of a multi-root bundle, tried as
            fallback for absolute markdown links not found under
            ``bundle_path``.

    Returns:
        FileReport with all fields populated.
    """
    rel_path = file_path.relative_to(bundle_path).as_posix()
    depth = len(file_path.relative_to(bundle_path).parts) - 1
    reserved_names = {name.lower() for name in reserved_files.values()}
    is_reserved = file_path.name.lower() in reserved_names

    # Statistics read leniently; the undecodable file is still non-conformant
    # (the validation stage reports it as F001).
    undecodable = False
    try:
        content = read_markdown(file_path)
    except UnicodeDecodeError:
        undecodable = True
        content = read_markdown(file_path, errors="replace")
    lines = len(content.splitlines())
    chars = len(content)
```
