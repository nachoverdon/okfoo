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

## API Documentation

````text
[module] parser

Parse and write OKF concept files (v0.3).

Thin layer over :mod:`okfoo.scanner` that turns frontmatter + body into a
:class:`okfoo.spec.Concept` and back, preserving unknown keys and key order so
a producer never rewrites values it did not change (OKF v0.3 §4).

[class] ConceptParseError

Raised when a file cannot be parsed as a concept.

[function] parse_concept

Parse one Markdown file into a :class:`Concept`.

Args:
    path: File to parse.
    root: Bundle root used for concept IDs and path resolution.
    strict: When True, raise :class:`ConceptParseError` for unreadable
        files or malformed frontmatter instead of returning ``None``.

Returns:
    The parsed concept, or ``None`` when the file has no frontmatter, an
    unparsable mapping, or no non-empty ``type`` (v0.3 §3.2). Reserved
    files (``index.md``/``log.md``) are never concepts.

[function] iter_concept_files

List concept-candidate Markdown files under ``root``.

Args:
    root: Bundle root.
    include_dot: Include files below dot-directories (off by default, per
        v0.3 §3.2 rule 4).
    follow_symlinks: Follow symlinked directories. Off by default so a
        bundle cannot escape its root.

Returns:
    Sorted absolute paths of ``.md`` files, excluding ``index.md`` and
    ``log.md`` at any level.

[function] load_bundle

Load every concept under ``root``.

Args:
    root: Bundle root.
    include_dot: Include dot-path Markdown files.
    follow_symlinks: Follow symlinked directories.

Returns:
    Parsed concepts in path order. Files that are not concepts are skipped.

[function] dump_frontmatter

Serialize a frontmatter mapping as YAML without reordering keys.

Args:
    frontmatter: Mapping to serialize.

Returns:
    YAML text (no surrounding ``---`` delimiters).

[function] serialize_concept

Render a concept back to Markdown with its frontmatter block.

Args:
    concept: Concept to render.
    body: Body override; defaults to ``concept.body``.

Returns:
    Full file content ending with a newline.

[function] write_concept

Write a concept to disk atomically.

Args:
    concept: Concept to write.
    path: Destination; defaults to ``concept.path``.

Returns:
    The path written.

Raises:
    ValueError: If neither argument provides a destination.

[function] new_concept

Create a minimal concept with frontmatter in canonical key order.

Args:
    concept_type: Required ``type`` value.
    title: Optional display name.
    description: Optional one-line summary.
    resource: Optional canonical URI of the underlying asset.
    tags: Optional tags.
    status: Optional lifecycle status (omitted when None).
    body: Markdown body.

Returns:
    A new :class:`Concept` with a populated ``frontmatter`` mapping.
````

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
        Parsed concepts in path order. Files that are not concepts are skipped.
    """
    concepts: list[Concept] = []
    for path in iter_concept_files(
        root, include_dot=include_dot, follow_symlinks=follow_symlinks
    ):
        concept = parse_concept(path, root=root)
        if concept is not None:
            concepts.append(concept)
    return concepts


@beartype
def dump_frontmatter(frontmatter: dict[str, Any]) -> str:
    """Serialize a frontmatter mapping as YAML without reordering keys.

    Args:
        frontmatter: Mapping to serialize.

    Returns:
        YAML text (no surrounding ``---`` delimiters).
    """
    return yaml.safe_dump(
        frontmatter,
        sort_keys=False,
        allow_unicode=True,
        default_flow_style=False,
        width=10000,
    )


@beartype
def serialize_concept(concept: Concept, *, body: str | None = None) -> str:
    """Render a concept back to Markdown with its frontmatter block.

    Args:
        concept: Concept to render.
        body: Body override; defaults to ``concept.body``.

    Returns:
        Full file content ending with a newline.
    """
    text = dump_frontmatter(concept.frontmatter)
    content_body = concept.body if body is None else body
    if content_body and not content_body.startswith("\n"):
        content_body = "\n" + content_body
    if content_body and not content_body.endswith("\n"):
        content_body += "\n"
    return f"---\n{text}---\n{content_body}"


@beartype
def write_concept(concept: Concept, path: Path | None = None) -> Path:
    """Write a concept to disk atomically.

    Args:
        concept: Concept to write.
        path: Destination; defaults to ``concept.path``.

    Returns:
        The path written.

    Raises:
        ValueError: If neither argument provides a destination.
    """
    destination = path or concept.path
    if destination is None:
        raise ValueError("concept has no path")
    destination.parent.mkdir(parents=True, exist_ok=True)
    tmp = destination.with_name(destination.name + ".tmp")
    tmp.write_text(serialize_concept(concept), encoding="utf-8")
    tmp.replace(destination)
    concept.path = destination.resolve()
    return destination


@beartype
def new_concept(
    *,
    concept_type: str,
    title: str | None = None,
    description: str | None = None,
    resource: str | None = None,
    tags: tuple[str, ...] = (),
    status: str | None = None,
    body: str = "",
) -> Concept:
    """Create a minimal concept with frontmatter in canonical key order.

    Args:
        concept_type: Required ``type`` value.
        title: Optional display name.
        description: Optional one-line summary.
        resource: Optional canonical URI of the underlying asset.
        tags: Optional tags.
        status: Optional lifecycle status (omitted when None).
        body: Markdown body.

    Returns:
        A new :class:`Concept` with a populated ``frontmatter`` mapping.
    """
    frontmatter: dict[str, Any] = {"type": concept_type}
    if title:
        frontmatter["title"] = title
    if description:
        frontmatter["description"] = description
    if resource:
        frontmatter["resource"] = resource
    if tags:
        frontmatter["tags"] = list(tags)
    if status:
        frontmatter["status"] = status
    concept = concept_from_frontmatter(frontmatter, body=body)
    assert concept is not None  # concept_type is non-empty
    return concept


__all__ = [
    "ConceptParseError",
    "dump_frontmatter",
    "iter_concept_files",
    "load_bundle",
    "new_concept",
    "parse_concept",
    "serialize_concept",
    "write_concept",
]
```
