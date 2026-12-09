---
type: Source
title: scanner.py
description: Source file src/okfoo/scanner.py (python).
resource: /src/okfoo/scanner.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:34:08+00:00'
sources:
- id: source
  resource: /src/okfoo/scanner.py
  title: src/okfoo/scanner.py
  last_modified: '2026-12-09T22:34:08+00:00'
x-okfoo-source-hash: a7e6715e453655428d61ca802cc451996acf9ac1f74d0577fc1ba98722c9789c
okf_id: okf_0430ba7a68e2dd3074c198dacfc728a1
---

# Overview

Auto-generated concept for `src/okfoo/scanner.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/scanner.py` |
| Bytes | 12408 |
| Lines | 394 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `Header` | 37 |
| class | `WikiLink` | 46 |
| class | `MarkdownLink` | 59 |
| function | `blank_code_spans` | 69 |
| class | `_AsWrittenLoader` | 100 |
| function | `_to_json_safe` | 116 |
| function | `read_markdown` | 135 |
| function | `parse_frontmatter` | 153 |
| function | `frontmatter_block` | 176 |
| function | `has_frontmatter_block` | 196 |
| function | `is_dot_path` | 213 |
| function | `_is_excluded` | 236 |
| function | `build_file_index` | 252 |
| function | `extract_wikilinks` | 281 |
| function | `extract_markdown_links` | 320 |
| function | `extract_headers` | 375 |

## Content

Excerpt of `src/okfoo/scanner.py` (captured at generation).

```python
# Adapted from okflint (https://github.com/mattdav/okflint).
# Copyright (c) 2026, Matthieu Daviaud. MIT License — see LICENSES/okflint-MIT.txt.
"""Shared Markdown file scanning primitives for OKF."""

from __future__ import annotations

import datetime
import fnmatch
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import unquote

import yaml
from beartype import beartype

_WIKILINK_RE = re.compile(r"\[\[([^\[\]#|]+?)(?:#([^\[\]|]*?))?(?:\|([^\[\]]*?))?\]\]")
# Destination: ``<...>`` form (group 2) or bare form (group 3) with spaces and
# balanced parentheses; optional quoted title; the title is not captured.
_MD_LINK_RE = re.compile(
    r"\[([^\[\]]*)\]\(\s*"
    r"(?:<([^<>\n]*)>|((?:[^()\n]|\([^()\n]*\))+?))"
    r"(?:\s+(?:\"[^\"\n]*\"|'[^'\n]*'))?\s*\)"
)
_FRONTMATTER_RE = re.compile(r"^---[ \t]*\r?\n(.*?)\r?\n---[ \t]*\r?\n?", re.DOTALL)
_INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
_HEADER_RE = re.compile(r"^(#{1,2})\s+(.+)$")
# RFC 3986 — un lien porteur d'un schéma est une URI absolue, jamais un
# chemin de la base : okfoo ne le résout pas. Le quantifieur "+" (≥ 2
# caractères) évite de prendre une lettre de lecteur Windows (C:/...) pour
# un schéma.
_URI_SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.\-]+:")


@dataclass
class Header:
    """Represents an H1 or H2 heading in a file."""

    level: int
    text: str
    line: int


@dataclass
class WikiLink:
    """Represents an Obsidian wikilink [[...]] in a file."""

    raw: str
    target: str
    alias: str | None
    section: str | None
    resolved_path: str | None
    broken: bool
    ambiguous: bool


@dataclass
class MarkdownLink:
    """Represents a markdown link [text](url) in a file."""

    text: str
    target: str
    is_external: bool
    broken: bool


@beartype
def blank_code_spans(content: str) -> str:
    """Blank out fenced code blocks and inline code spans.

    Allows link extraction without false positives inside code zones.
    Replaces code zone content with spaces while preserving character
    positions (line numbers unchanged). An unclosed fence at end of file
    is treated as open until EOF.

    Args:
        content: Raw file body (after frontmatter).

    Returns:
        Content with code blocks masked by spaces.
    """
    lines = content.split("\n")
    result: list[str] = []
    in_fence = False
    for line in lines:
        stripped = line.strip()
        indent = len(line) - len(line.lstrip())
        if indent < 4 and (stripped.startswith("```") or stripped.startswith("~~~")):
            in_fence = not in_fence
            result.append(" " * len(line))
            continue
        if in_fence:
            result.append(" " * len(line))
        else:
            result.append(_INLINE_CODE_RE.sub(lambda m: " " * len(m.group()), line))
    return "\n".join(result)


class _AsWrittenLoader(yaml.SafeLoader):
    """SafeLoader keeping dates and timestamps as the strings written."""


# Drop the implicit timestamp resolver (OKF v0.2 §5: keep each value as
# written). The resolver table is shared with SafeLoader, so copy it first.
_AsWrittenLoader.yaml_implicit_resolvers = {
    first: [
        (tag, regexp)
        for tag, regexp in resolvers
        if tag != "tag:yaml.org,2002:timestamp"
    ]
    for first, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


def _to_json_safe(obj: Any) -> Any:
    """Convert non-JSON-serialisable types from YAML parsing.

    Args:
        obj: Arbitrary value returned by the frontmatter loader.
```
