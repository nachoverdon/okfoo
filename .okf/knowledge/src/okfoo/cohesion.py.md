---
type: Source
title: cohesion.py
description: Source file src/okfoo/cohesion.py (python).
resource: /src/okfoo/cohesion.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:34:08+00:00'
sources:
- id: source
  resource: /src/okfoo/cohesion.py
  title: src/okfoo/cohesion.py
  last_modified: '2026-12-09T22:34:08+00:00'
x-okfoo-source-hash: 4bd6daac29d1376368e6e907a03c58c2be136fdbfa0b9dbb978ea578ba6a25a8
okf_id: okf_3416e43e6ada7a01628a9fb6a82150ac
---

# Overview

Auto-generated concept for `src/okfoo/cohesion.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/cohesion.py` |
| Bytes | 8114 |
| Lines | 255 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `Section` | 23 |
| class | `Component` | 34 |
| class | `CohesionResult` | 41 |
| function | `tokenize` | 48 |
| function | `_make_section` | 53 |
| function | `split_into_sections` | 62 |
| function | `_absorb` | 101 |
| function | `merge_micro_sections` | 122 |
| function | `compute_tfidf_vectors` | 150 |
| function | `_cosine` | 176 |
| function | `build_similarity_matrix` | 186 |
| function | `_find` | 199 |
| function | `_union` | 206 |
| function | `find_components` | 212 |
| function | `analyze_cohesion` | 228 |

## Content

Excerpt of `src/okfoo/cohesion.py` (captured at generation).

```python
# Adapted from okflint (https://github.com/mattdav/okflint).
# Copyright (c) 2026, Matthieu Daviaud. MIT License — see LICENSES/okflint-MIT.txt.
"""Semantic cohesion scoring for markdown sections (S202 calibration core).

Pure functions only: no I/O, no printing, no CLI. See scripts/calibrate_cohesion.py
for the disposable scaffolding that drives this module on real files.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass

from okfoo.scanner import blank_code_spans, parse_frontmatter

_HEADER_LINE_RE = re.compile(r"^(#{1,6})\s+(.+)$")
_TOKEN_RE = re.compile(r"[^\W_]+", re.UNICODE)


@dataclass
class Section:
    """A document section after splitting and micro-section merging."""

    title: str | None
    level: int | None
    line: int
    body: str
    token_count: int


@dataclass
class Component:
    """A connected component of sections linked by cosine similarity > tau."""

    section_indices: list[int]


@dataclass
class CohesionResult:
    """Full output of a cohesion analysis for one document."""

    sections: list[Section]
    components: list[Component]


def tokenize(text: str) -> list[str]:
    """Lowercase, split on non-alphanumeric boundaries, drop single characters."""
    return [t for t in _TOKEN_RE.findall(text.lower()) if len(t) >= 2]


def _make_section(
    title: str | None, level: int | None, line: int, body_lines: list[str]
) -> Section:
    body = "\n".join(body_lines).strip("\n")
    return Section(
        title=title, level=level, line=line, body=body, token_count=len(tokenize(body))
    )


def split_into_sections(
    safe_body: str, title_levels: set[int] | None = None
) -> list[Section]:
    """Split a code-fence-masked body into sections at every heading line.

    Args:
        safe_body: Document body with frontmatter removed and code fences blanked.
        title_levels: Heading levels that count as section boundaries. None means
            all levels (H1-H6) are boundaries.

    Returns:
        List of Section, including a leading preamble section (title=None).
    """
    lines = safe_body.split("\n")
    sections: list[Section] = []
    current_title: str | None = None
    current_level: int | None = None
    current_line = 1
    current_lines: list[str] = []

    for i, line in enumerate(lines, start=1):
        m = _HEADER_LINE_RE.match(line)
        if m and (title_levels is None or len(m.group(1)) in title_levels):
            sections.append(
                _make_section(current_title, current_level, current_line, current_lines)
            )
            current_title = m.group(2).strip()
            current_level = len(m.group(1))
            current_line = i
            current_lines = []
            continue
        current_lines.append(line)

    sections.append(
        _make_section(current_title, current_level, current_line, current_lines)
    )
    return sections


def _absorb(sections: list[Section], index: int, target: int) -> list[Section]:
    donor = sections[index]
    receiver = sections[target]
    if index < target:
        combined_body = f"{donor.body}\n{receiver.body}".strip("\n")
    else:
        combined_body = f"{receiver.body}\n{donor.body}".strip("\n")

    merged_section = Section(
        title=receiver.title,
        level=receiver.level,
        line=receiver.line,
        body=combined_body,
        token_count=len(tokenize(combined_body)),
    )
    result = list(sections)
    result[target] = merged_section
    del result[index]
    return result
```
