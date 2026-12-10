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
  at: '2026-12-10T12:20:24+00:00'
sources:
- id: source
  resource: /src/okfoo/watch.py
  title: src/okfoo/watch.py
  last_modified: '2026-12-10T12:20:24+00:00'
x-okfoo-source-hash: 0fb2a8724201bcacbb2a725eaa5ff2149a750c52131c8dcc127e44c0327f96cf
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
| Bytes | 4743 |
| Lines | 170 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `fingerprint` | 66 |
| function | `_walk` | 101 |
| function | `watch` | 116 |

## API Documentation

````text
[module] watch

Polling watcher that refreshes the bundle when the working tree changes.

A dependency-free alternative to okf's ``fsnotify``-based watch daemon: it
fingerprints the scanned files and runs an incremental sync when the
fingerprint changes. ``--once`` performs a single cycle (useful in tests and
CI); the default loops until interrupted.

[function] fingerprint

Hash the scanned working tree's relative paths, sizes and mtimes.

[function] watch

Poll ``repo`` and sync on change.

Args:
    repo: Repository root.
    output: Bundle output directory.
    interval: Seconds between fingerprints.
    once: Run a single fingerprint/sync cycle and return.
    quiet: Suppress per-cycle output.
    jobs: Worker threads for generation (0 = CPU count).
    api_concepts: Also emit per-symbol ``API`` concepts for large files.
    api_min_lines: Minimum source line count for API concepts.
    api_max_per_file: Cap on per-symbol concepts per source file.
    on_change: Optional callback invoked with each generate report.
````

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
    DEFAULT_API_MAX_PER_FILE,
    DEFAULT_API_MIN_LINES,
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
    jobs: int = 0,
    api_concepts: bool = False,
    api_min_lines: int = DEFAULT_API_MIN_LINES,
    api_max_per_file: int = DEFAULT_API_MAX_PER_FILE,
    on_change: Callable[[GenerateReport], None] | None = None,
) -> None:
    """Poll ``repo`` and sync on change.

    Args:
        repo: Repository root.
        output: Bundle output directory.
        interval: Seconds between fingerprints.
        once: Run a single fingerprint/sync cycle and return.
        quiet: Suppress per-cycle output.
        jobs: Worker threads for generation (0 = CPU count).
        api_concepts: Also emit per-symbol ``API`` concepts for large files.
        api_min_lines: Minimum source line count for API concepts.
        api_max_per_file: Cap on per-symbol concepts per source file.
        on_change: Optional callback invoked with each generate report.
    """
    root = git_root(repo)
    previous: str | None = None
    while True:
        current = fingerprint(root)
        if current != previous:
            report = generate(
                root,
                output=output,
                incremental=True,
                jobs=jobs,
                api_concepts=api_concepts,
                api_min_lines=api_min_lines,
                api_max_per_file=api_max_per_file,
            )
            if on_change is not None:
                on_change(report)
            if not quiet:
                print(
                    f"sync: written={len(report.written)} "
                    f"unchanged={len(report.unchanged)} pruned={len(report.pruned)}"
                )
            previous = current
        if once:
            return
        time.sleep(max(interval, 0.1))


__all__ = ["fingerprint", "watch"]
```
