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
  at: '2026-12-10T13:28:27+00:00'
sources:
- id: source
  resource: /src/okfoo/capture.py
  title: src/okfoo/capture.py
  last_modified: '2026-12-10T13:28:27+00:00'
x-okfoo-source-hash: ca05bb5ecc698717d0cafa45c16d532539944beb2a60906c4a9db2fb71a1dc1c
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
| Bytes | 10006 |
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

## API Documentation

````text
[module] capture

Durable knowledge capture (ported from okf's MCP write tools).

Writes explicit, well-bounded concepts into the bundle:

* **note** — a durable ``Note`` in ``notes/`` (``memory_state: proposed``),
* **feedback** — a ``Feedback`` concept in ``feedback/``,
* **log** — a dated bullet appended to the bundle's ``log.md``.

Every write requires an idempotency key, enforces size limits and sanitised
slugs, and never accepts a caller-supplied path. This keeps agent-driven
capture safe and Git-auditable.

[class] CaptureError

Raised for invalid or conflicting capture requests.

[class] CaptureResult

Outcome of one capture write.

[function] slugify

Turn arbitrary text into a safe lowercase slug.

[class] _IdempotencyStore

Small JSON map of idempotency key → written path.

[function] capture_note

Create a durable note, idempotently.

Args:
    bundle: Bundle root.
    title: Note title.
    body: Markdown body.
    idempotency_key: Stable caller key; a replay returns the same file.
    tags: Optional tags.

Returns:
    A :class:`CaptureResult`.

Raises:
    CaptureError: On invalid input or an idempotency conflict.

[function] capture_feedback

Create a feedback concept, idempotently.

[function] append_log

Append a dated entry to ``log.md`` (newest date first).

Args:
    bundle: Bundle root.
    entry: Prose entry.
    idempotency_key: Optional replay key.

Returns:
    A :class:`CaptureResult` pointing at ``log.md``.

Raises:
    CaptureError: On invalid input.
````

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
    return (slug or fallback)[:64].strip("-") or "capture"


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
        if entry.get("path") and path.exists():
            return path
        return None

    @beartype
    def put(self, key: str, *, path: Path, tool: str) -> None:
        self._data[key] = {"path": str(path), "tool": tool}
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_name(self.path.name + ".tmp")
        tmp.write_text(
            json.dumps(self._data, indent=2, sort_keys=True), encoding="utf-8"
        )
        tmp.replace(self.path)


@beartype
def _capture_path(bundle: Path, directory: str, title: str, key: str) -> Path:
    digest = hashlib.sha256(key.encode("utf-8")).hexdigest()[:12]
    return bundle / directory / f"{slugify(title)}-{digest}.md"


@beartype
def _render_note(
    title: str,
    body: str,
    tags: tuple[str, ...],
    key: str,
    stamp: str,
) -> str:
    concept = new_concept(
        concept_type="Note",
        title=title,
        description=f"Durable note captured via okfoo ({key}).",
        tags=tags,
        status="draft",
        body=body,
    )
    concept.frontmatter["generated"] = {"by": CAPTURE_ACTOR, "at": stamp}
    concept.frontmatter["memory_state"] = "proposed"
    concept.frontmatter["memory_confidence"] = 0.5
    concept.frontmatter["x-okfoo-idempotency-key"] = key
    return serialize_concept(concept)


@beartype
def _render_feedback(
    title: str,
    body: str,
    tags: tuple[str, ...],
    key: str,
    stamp: str,
) -> str:
    concept = new_concept(
        concept_type="Feedback",
        title=title,
        description=f"Feedback captured via okfoo ({key}).",
        tags=tags,
        status="draft",
        body=body,
    )
    concept.frontmatter["generated"] = {"by": CAPTURE_ACTOR, "at": stamp}
    concept.frontmatter["memory_state"] = "proposed"
    concept.frontmatter["memory_confidence"] = 0.5
    concept.frontmatter["x-okfoo-idempotency-key"] = key
    return serialize_concept(concept)


@beartype
def capture_note(
    bundle: Path,
    *,
    title: str,
    body: str,
    idempotency_key: str,
    tags: list[str] | tuple[str, ...] = (),
) -> CaptureResult:
    """Create a durable note, idempotently.

    Args:
        bundle: Bundle root.
        title: Note title.
        body: Markdown body.
        idempotency_key: Stable caller key; a replay returns the same file.
        tags: Optional tags.

    Returns:
        A :class:`CaptureResult`.

    Raises:
        CaptureError: On invalid input or an idempotency conflict.
    """
    key = _validate_key(idempotency_key)
    title = _validate_title(title)
    body = _validate_body(body)
    tags = _validate_tags(tags)
    bundle = bundle.resolve()
    store = _IdempotencyStore(bundle)
    existing = store.get(key)
    if existing is not None:
        return CaptureResult(existing, False, "note", key)

    path = _capture_path(bundle, "notes", title, key)
    stamp = datetime.now(UTC).replace(microsecond=0).isoformat()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(_render_note(title, body, tags, key, stamp), encoding="utf-8")
    store.put(key, path=path, tool="note")
    return CaptureResult(path, True, "note", key)


@beartype
def capture_feedback(
    bundle: Path,
    *,
    title: str,
    body: str,
    idempotency_key: str,
    tags: list[str] | tuple[str, ...] = (),
) -> CaptureResult:
    """Create a feedback concept, idempotently."""
    key = _validate_key(idempotency_key)
    title = _validate_title(title)
    body = _validate_body(body)
    tags = _validate_tags(tags)
    bundle = bundle.resolve()
    store = _IdempotencyStore(bundle)
    existing = store.get(key)
    if existing is not None:
        return CaptureResult(existing, False, "feedback", key)

    path = _capture_path(bundle, "feedback", title, key)
    stamp = datetime.now(UTC).replace(microsecond=0).isoformat()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(_render_feedback(title, body, tags, key, stamp), encoding="utf-8")
    store.put(key, path=path, tool="feedback")
    return CaptureResult(path, True, "feedback", key)


@beartype
def _render_log(existing: str, entry: str, today: str) -> str:
    bullet = f"* **Update**: {entry.strip()}"
    if not existing.strip():
        return f"# Directory Update Log\n\n## {today}\n{bullet}\n"

    lines = existing.splitlines()
    heading = f"## {today}"
    if heading in lines:
        index = lines.index(heading)
        insert_at = index + 1
        for i in range(index + 1, len(lines)):
            if lines[i].startswith("## "):
                break
            if lines[i].strip():
                insert_at = i + 1
        lines.insert(insert_at, bullet)
    else:
        insert_at = 0
        for i, line in enumerate(lines):
            if line.startswith("# "):
                insert_at = i + 1
                break
        while insert_at < len(lines) and not lines[insert_at].strip():
            insert_at += 1
        lines[insert_at:insert_at] = [heading, bullet, ""]
    text = "\n".join(lines)
    return text if text.endswith("\n") else text + "\n"


@beartype
def append_log(
    bundle: Path, *, entry: str, idempotency_key: str | None = None
) -> CaptureResult:
    """Append a dated entry to ``log.md`` (newest date first).

    Args:
        bundle: Bundle root.
        entry: Prose entry.
        idempotency_key: Optional replay key.

    Returns:
        A :class:`CaptureResult` pointing at ``log.md``.

    Raises:
        CaptureError: On invalid input.
    """
    text = entry.strip()
    if not text:
        raise CaptureError("entry must not be empty")
    if len(text) > MAX_ENTRY_CHARS:
        raise CaptureError(f"entry exceeds {MAX_ENTRY_CHARS} characters")
    bundle = bundle.resolve()
    path = bundle / "log.md"
    key = ""
    if idempotency_key is not None:
        key = _validate_key(idempotency_key)
        store = _IdempotencyStore(bundle)
        existing = store.get(key)
        if existing is not None:
            return CaptureResult(existing, False, "log", key)

    existing_text = path.read_text(encoding="utf-8") if path.exists() else ""
    today = datetime.now(UTC).date().isoformat()
    path.write_text(_render_log(existing_text, text, today), encoding="utf-8")
    if key:
        _IdempotencyStore(bundle).put(key, path=path, tool="log")
    return CaptureResult(path, True, "log", key or "")


__all__ = [
    "CAPTURE_ACTOR",
    "CaptureError",
    "CaptureResult",
    "append_log",
    "capture_feedback",
    "capture_note",
    "slugify",
]
```
