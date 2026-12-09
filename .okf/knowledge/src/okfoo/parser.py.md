---
type: Source
title: parser.py
description: Source file src/okfoo/parser.py (python).
resource: /src/okfoo/parser.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /src/okfoo/parser.py
  title: src/okfoo/parser.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: 957d751fdaf5b64c8b0e6b1567124b4d1b4e118693d899ea283dfe438febbf1a
okf_id: okf_1d25ef5b86c6a6089a62bc29bfa24b91
---

# Overview

Auto-generated concept for `src/okfoo/parser.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/parser.py` |
| Bytes | 7375 |
| Lines | 247 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `ConceptParseError` | 26 |
| function | `parse_concept` | 31 |
| function | `iter_concept_files` | 75 |
| function | `load_bundle` | 110 |
| function | `dump_frontmatter` | 134 |
| function | `serialize_concept` | 153 |
| function | `write_concept` | 173 |
| function | `new_concept` | 198 |

## Content

Excerpt of `src/okfoo/parser.py` (captured at generation).

```python
"""Parse and write OKF concept files (v0.3).

Thin layer over :mod:`okfoo.scanner` that turns frontmatter + body into a
:class:`okfoo.spec.Concept` and back, preserving unknown keys and key order so
a producer never rewrites values it did not change (OKF v0.3 §4).
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml
from beartype import beartype

from okfoo.scanner import (
    has_frontmatter_block,
    is_dot_path,
    parse_frontmatter,
    read_markdown,
)
from okfoo.spec import Concept, concept_from_frontmatter


class ConceptParseError(ValueError):
    """Raised when a file cannot be parsed as a concept."""


@beartype
def parse_concept(
    path: Path, *, root: Path | None = None, strict: bool = False
) -> Concept | None:
    """Parse one Markdown file into a :class:`Concept`.

    Args:
        path: File to parse.
        root: Bundle root used for concept IDs and path resolution.
        strict: When True, raise :class:`ConceptParseError` for unreadable
            files or malformed frontmatter instead of returning ``None``.

    Returns:
        The parsed concept, or ``None`` when the file has no frontmatter, an
        unparsable mapping, or no non-empty ``type`` (v0.3 §3.2). Reserved
        files (``index.md``/``log.md``) are never concepts.
    """
    if path.name in {"index.md", "log.md"}:
        return None
    try:
        content = read_markdown(path)
    except (OSError, UnicodeDecodeError) as exc:
        if strict:
            raise ConceptParseError(f"{path}: {exc}") from exc
        return None

    if not has_frontmatter_block(content):
        return None
    frontmatter, body = parse_frontmatter(content)
    if frontmatter is None:
        if strict:
            raise ConceptParseError(f"{path}: frontmatter is not a YAML mapping")
        return None
    concept = concept_from_frontmatter(
        frontmatter,
        body=body,
        path=path.resolve(),
        root=root.resolve() if root else None,
    )
    if concept is None and strict:
        raise ConceptParseError(f"{path}: missing or empty 'type'")
    return concept


@beartype
def iter_concept_files(
    root: Path, *, include_dot: bool = False, follow_symlinks: bool = False
) -> list[Path]:
    """List concept-candidate Markdown files under ``root``.

    Args:
        root: Bundle root.
        include_dot: Include files below dot-directories (off by default, per
            v0.3 §3.2 rule 4).
        follow_symlinks: Follow symlinked directories. Off by default so a
            bundle cannot escape its root.

    Returns:
        Sorted absolute paths of ``.md`` files, excluding ``index.md`` and
        ``log.md`` at any level.
    """
    root = root.resolve()
    files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=follow_symlinks):
        current = Path(dirpath)
        if not include_dot:
            dirnames[:] = [d for d in dirnames if not d.startswith(".")]
        for name in filenames:
            if not name.endswith(".md"):
                continue
            if name in {"index.md", "log.md"}:
                continue
            candidate = (current / name).resolve()
            if not include_dot and is_dot_path(candidate, root):
                continue
            files.append(candidate)
    return sorted(files)


@beartype
def load_bundle(
    root: Path, *, include_dot: bool = False, follow_symlinks: bool = False
) -> list[Concept]:
    """Load every concept under ``root``.

    Args:
        root: Bundle root.
        include_dot: Include dot-path Markdown files.
        follow_symlinks: Follow symlinked directories.

    Returns:
```
