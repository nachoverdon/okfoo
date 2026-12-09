---
type: Source
title: watch.py
description: Source file src/okfoo/watch.py (python).
resource: /src/okfoo/watch.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /src/okfoo/watch.py
  title: src/okfoo/watch.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: f255ab1a167a6d1d45ca07010a2d76d8d7a697883478f970bafc873063675f95
okf_id: okf_51b1d7cc31ae9b8884d96c5eedefc57a
---

# Overview

Auto-generated concept for `src/okfoo/watch.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/watch.py` |
| Bytes | 4029 |
| Lines | 152 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `fingerprint` | 64 |
| function | `_walk` | 99 |
| function | `watch` | 114 |

## Content

Excerpt of `src/okfoo/watch.py` (captured at generation).

```python
"""Polling watcher that refreshes the bundle when the working tree changes.

A dependency-free alternative to okf's ``fsnotify``-based watch daemon: it
fingerprints the scanned files and runs an incremental sync when the
fingerprint changes. ``--once`` performs a single cycle (useful in tests and
CI); the default loops until interrupted.
"""

from __future__ import annotations

import hashlib
import time
from collections.abc import Callable
from pathlib import Path

from beartype import beartype

from okfoo.generate import (
    DEFAULT_EXCLUDES,
    DEFAULT_MAX_BYTES,
    DEFAULT_MAX_FILES,
    DEFAULT_OUTPUT,
    GenerateReport,
    generate,
    git_root,
)

_BINARY_SUFFIXES = frozenset(
    {
        ".png",
        ".jpg",
        ".jpeg",
        ".gif",
        ".bmp",
        ".ico",
        ".webp",
        ".pdf",
        ".zip",
        ".gz",
        ".tar",
        ".bz2",
        ".xz",
        ".7z",
        ".rar",
        ".mp3",
        ".mp4",
        ".woff",
        ".woff2",
        ".ttf",
        ".otf",
        ".pyc",
        ".so",
        ".dylib",
        ".dll",
        ".exe",
        ".bin",
        ".o",
        ".a",
    }
)


@beartype
def fingerprint(
    repo: Path,
    *,
    excludes: tuple[str, ...] = DEFAULT_EXCLUDES,
    max_files: int = DEFAULT_MAX_FILES,
    max_bytes: int = DEFAULT_MAX_BYTES,
) -> str:
    """Hash the scanned working tree's relative paths, sizes and mtimes."""
    root = git_root(repo)
    digest = hashlib.sha256()
    count = 0
    for dirpath, _dirnames, filenames in sorted(
        _walk(root, excludes), key=lambda item: item[0]
    ):
        for name in sorted(filenames):
            path = Path(dirpath) / name
            if path.suffix.lower() in _BINARY_SUFFIXES:
                continue
            relative_path = path.relative_to(root)
            if any(part.startswith(".") for part in relative_path.parts):
                continue
            try:
                stat = path.stat()
            except OSError:
                continue
            if stat.st_size > max_bytes:
                continue
            relative = relative_path.as_posix()
            digest.update(f"{relative}\0{stat.st_size}\0{stat.st_mtime_ns}\n".encode())
            count += 1
            if count >= max_files:
                return digest.hexdigest()
    return digest.hexdigest()


def _walk(
    root: Path, excludes: tuple[str, ...]
) -> list[tuple[str, list[str], list[str]]]:
    import os

    result: list[tuple[str, list[str], list[str]]] = []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames[:] = [
            d for d in dirnames if d not in excludes and not d.startswith(".")
        ]
        result.append((dirpath, dirnames, filenames))
    return result


@beartype
def watch(
    repo: Path,
    *,
    output: Path = DEFAULT_OUTPUT,
    interval: float = 1.0,
    once: bool = False,
    quiet: bool = False,
```
