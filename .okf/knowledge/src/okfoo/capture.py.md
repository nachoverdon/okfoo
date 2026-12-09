---
type: Source
title: capture.py
description: Source file src/okfoo/capture.py (python).
resource: /src/okfoo/capture.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /src/okfoo/capture.py
  title: src/okfoo/capture.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: 15771aba5b03370e23d42f9bb3c24667201fa5f63f656884601983c9b63cb725
okf_id: okf_e245df260613bffce1296d7908be5260
---

# Overview

Auto-generated concept for `src/okfoo/capture.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/capture.py` |
| Bytes | 9982 |
| Lines | 336 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `CaptureError` | 37 |
| class | `CaptureResult` | 42 |
| function | `_validate_key` | 52 |
| function | `_validate_body` | 59 |
| function | `_validate_title` | 68 |
| function | `_validate_tags` | 78 |
| function | `slugify` | 91 |
| class | `_IdempotencyStore` | 97 |
| method | `_IdempotencyStore.__init__` | 100 |
| method | `_IdempotencyStore.get` | 116 |
| method | `_IdempotencyStore.put` | 126 |
| function | `_capture_path` | 137 |
| function | `_render_note` | 143 |
| function | `_render_feedback` | 166 |
| function | `capture_note` | 189 |
| function | `capture_feedback` | 231 |
| function | `_render_log` | 259 |
| function | `append_log` | 289 |

## Content

Excerpt of `src/okfoo/capture.py` (captured at generation).

```python
"""Durable knowledge capture (ported from okf's MCP write tools).

Writes explicit, well-bounded concepts into the bundle:

* **note** — a durable ``Note`` in ``notes/`` (``memory_state: proposed``),
* **feedback** — a ``Feedback`` concept in ``feedback/``,
* **log** — a dated bullet appended to the bundle's ``log.md``.

Every write requires an idempotency key, enforces size limits and sanitised
slugs, and never accepts a caller-supplied path. This keeps agent-driven
capture safe and Git-auditable.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from beartype import beartype

from okfoo.parser import new_concept, serialize_concept

CAPTURE_ACTOR = "okfoo/mcp"
MAX_BODY_BYTES = 64 * 1024
MAX_TITLE_CHARS = 256
MAX_ENTRY_CHARS = 4096
MAX_TAGS = 16
MAX_TAG_CHARS = 64
_IDEMPOTENCY_RE = re.compile(r"^[A-Za-z0-9._:-]{1,128}$")
_SLUG_RE = re.compile(r"[^a-z0-9]+")


class CaptureError(ValueError):
    """Raised for invalid or conflicting capture requests."""


@dataclass(frozen=True)
class CaptureResult:
    """Outcome of one capture write."""

    path: Path
    created: bool
    tool: str
    idempotency_key: str


@beartype
def _validate_key(key: str) -> str:
    if not _IDEMPOTENCY_RE.match(key):
        raise CaptureError("idempotency_key must match ^[A-Za-z0-9._:-]{1,128}$")
    return key


@beartype
def _validate_body(body: str) -> str:
    if not body.strip():
        raise CaptureError("body must not be empty")
    if len(body.encode("utf-8")) > MAX_BODY_BYTES:
        raise CaptureError(f"body exceeds {MAX_BODY_BYTES} bytes")
    return body


@beartype
def _validate_title(title: str) -> str:
    title = title.strip()
    if not title:
        raise CaptureError("title must not be empty")
    if len(title) > MAX_TITLE_CHARS:
        raise CaptureError(f"title exceeds {MAX_TITLE_CHARS} characters")
    return title


@beartype
def _validate_tags(tags: list[str] | tuple[str, ...]) -> tuple[str, ...]:
    cleaned: list[str] = []
    for tag in tags:
        if not isinstance(tag, str):
            continue
        value = tag.strip()
        if not value or len(value) > MAX_TAG_CHARS:
            continue
        cleaned.append(value)
    return tuple(cleaned[:MAX_TAGS])


@beartype
def slugify(value: str, *, fallback: str = "capture") -> str:
    """Turn arbitrary text into a safe lowercase slug."""
    slug = _SLUG_RE.sub("-", value.lower()).strip("-")
    return (slug or fallback)[:64]


class _IdempotencyStore:
    """Small JSON map of idempotency key → written path."""

    def __init__(self, bundle: Path) -> None:
        self.path = bundle / ".okfoo" / "idempotency.json"
        self._data: dict[str, dict[str, str]] = {}
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            raw = {}
        if isinstance(raw, dict):
            for key, value in raw.items():
                if isinstance(value, dict):
                    self._data[str(key)] = {
                        "path": str(value.get("path", "")),
                        "tool": str(value.get("tool", "")),
                    }

    @beartype
    def get(self, key: str) -> Path | None:
        entry = self._data.get(key)
        if not entry:
            return None
        path = Path(entry.get("path", ""))
```
