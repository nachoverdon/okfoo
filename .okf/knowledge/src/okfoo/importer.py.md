---
type: Source
title: importer.py
description: Source file src/okfoo/importer.py (python).
resource: /src/okfoo/importer.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /src/okfoo/importer.py
  title: src/okfoo/importer.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: 3508c629110f05b99c13da7f0a576870d87d51f7833f3b9cf2f79a66ead9abdb
okf_id: okf_9340cbf860cfa0cf32dea3a2f53b9b6f
---

# Overview

Auto-generated concept for `src/okfoo/importer.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/importer.py` |
| Bytes | 15406 |
| Lines | 495 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `ImportError_` | 45 |
| class | `ImportResult` | 50 |
| class | `_HTMLTextExtractor` | 64 |
| method | `_HTMLTextExtractor.__init__` | 69 |
| method | `_HTMLTextExtractor.handle_starttag` | 74 |
| method | `_HTMLTextExtractor.handle_endtag` | 80 |
| method | `_HTMLTextExtractor.handle_data` | 86 |
| method | `_HTMLTextExtractor.text` | 90 |
| function | `_convert_markdown` | 96 |
| function | `_convert_text` | 109 |
| function | `_convert_csv` | 115 |
| function | `_escape_cell` | 134 |
| function | `_convert_html` | 139 |
| function | `_convert_pdf` | 160 |
| function | `_convert_docx` | 176 |
| function | `_convert_xlsx` | 190 |
| function | `_convert_pptx` | 215 |
| function | `convert` | 247 |
| function | `_first_heading` | 273 |
| function | `chunk_markdown` | 282 |
| function | `_target_for` | 331 |
| function | `_render_document` | 342 |
| function | `import_document` | 371 |
| function | `import_documents` | 458 |

## Content

Excerpt of `src/okfoo/importer.py` (captured at generation).

```python
"""Import real documents into an OKF bundle.

Ported from ``superops-team/okf``'s ``okf add`` pipeline. Conversion is
best-effort and dependency-optional: PDF, DOCX, XLSX, PPTX and HTML support is
enabled when the corresponding library is installed, while Markdown, text and
CSV work with the standard library alone.

Long documents are additionally split into heading-aware ``__cN`` concepts so
semantic search can retrieve inside a large file, mirroring okf's lifecycle.
"""

from __future__ import annotations

import csv
import io
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from html.parser import HTMLParser
from pathlib import Path

from beartype import beartype

from okfoo.parser import new_concept, serialize_concept

IMPORTER_ACTOR = "okfoo/importer"
SUPPORTED_EXTENSIONS: frozenset[str] = frozenset(
    {
        ".md",
        ".markdown",
        ".txt",
        ".csv",
        ".html",
        ".htm",
        ".pdf",
        ".docx",
        ".xlsx",
        ".pptx",
    }
)
DEFAULT_CHUNK_WORDS = 2000
MAX_CHUNK_CHARS = 1024


class ImportError_(RuntimeError):
    """Raised when a document cannot be converted."""


@dataclass(frozen=True)
class ImportResult:
    """Outcome of importing one document."""

    source: Path
    concepts: tuple[Path, ...]
    title: str
    warnings: tuple[str, ...] = ()


# ---------------------------------------------------------------------------
# Converters
# ---------------------------------------------------------------------------


class _HTMLTextExtractor(HTMLParser):
    """Minimal HTML-to-text fallback when ``markdownify`` is unavailable."""

    _BLOCK = {"p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6"}

    def __init__(self) -> None:
        super().__init__()
        self._parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style"}:
            self._skip += 1
        elif tag in self._BLOCK:
            self._parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style"} and self._skip:
            self._skip -= 1
        elif tag in self._BLOCK:
            self._parts.append("\n")

    def handle_data(self, data: str) -> None:
        if not self._skip:
            self._parts.append(data)

    def text(self) -> str:
        joined = "".join(self._parts)
        return re.sub(r"\n{3,}", "\n\n", joined).strip()


@beartype
def _convert_markdown(path: Path) -> tuple[str, str, list[str]]:
    content = path.read_text(encoding="utf-8", errors="replace")
    # Strip an existing frontmatter block; OKF keeps metadata in frontmatter.
    match = re.match(r"^---\n.*?\n---\n?", content, re.DOTALL)
    if match:
        content = content[match.end() :]
    title = (
        _first_heading(content) or path.stem.replace("-", " ").replace("_", " ").title()
    )
    return content.strip(), title, []


@beartype
def _convert_text(path: Path) -> tuple[str, str, list[str]]:
    content = path.read_text(encoding="utf-8", errors="replace").strip()
    return content, path.stem.replace("-", " ").replace("_", " ").title(), []


@beartype
def _convert_csv(path: Path) -> tuple[str, str, list[str]]:
    raw = path.read_text(encoding="utf-8", errors="replace")
    reader = csv.reader(io.StringIO(raw))
    rows = list(reader)
    if not rows:
        return "", path.stem.title(), ["empty CSV"]
```
