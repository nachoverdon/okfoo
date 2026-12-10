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
  at: '2026-12-10T14:49:06+00:00'
sources:
- id: source
  resource: /src/okfoo/watch.py
  title: src/okfoo/watch.py
  last_modified: '2026-12-10T14:49:06+00:00'
x-okfoo-source-hash: d854b8e4ca63a62a6f315a9a61db42ab53efb56fac535500e0365157be909bd9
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
| Bytes | 4336 |
| Lines | 138 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `fingerprint` | 33 |
| function | `watch` | 64 |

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
    verbose: List skipped paths.
    jobs: Worker threads for generation (0 = CPU count).
    excludes: Path components or glob patterns to skip.
    includes: Paths or globs that override gitignore/excludes.
    use_gitignore: In Git work trees, skip ignored untracked files.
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
from collections.abc import Callable, Iterable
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
    _candidate_files,
    generate,
    git_root,
)


@beartype
def fingerprint(
    repo: Path,
    *,
    excludes: Iterable[str] = DEFAULT_EXCLUDES,
    includes: Iterable[str] = (),
    use_gitignore: bool = True,
    max_files: int = DEFAULT_MAX_FILES,
    max_bytes: int = DEFAULT_MAX_BYTES,
) -> str:
    """Hash the scanned working tree's relative paths, sizes and mtimes."""
    root = git_root(repo)
    digest = hashlib.sha256()
    candidates = _candidate_files(
        root,
        excludes=excludes,
        includes=includes,
        use_gitignore=use_gitignore,
    )
    for path in candidates[:max_files]:
        try:
            stat = path.stat()
        except OSError:
            continue
        if stat.st_size > max_bytes:
            continue
        relative = path.resolve().relative_to(root).as_posix()
        digest.update(f"{relative}\0{stat.st_size}\0{stat.st_mtime_ns}\n".encode())
    return digest.hexdigest()


@beartype
def watch(
    repo: Path,
    *,
    output: Path = DEFAULT_OUTPUT,
    interval: float = 1.0,
    once: bool = False,
    quiet: bool = False,
    verbose: bool = False,
    jobs: int = 0,
    excludes: Iterable[str] = DEFAULT_EXCLUDES,
    includes: Iterable[str] = (),
    use_gitignore: bool = True,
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
        verbose: List skipped paths.
        jobs: Worker threads for generation (0 = CPU count).
        excludes: Path components or glob patterns to skip.
        includes: Paths or globs that override gitignore/excludes.
        use_gitignore: In Git work trees, skip ignored untracked files.
        api_concepts: Also emit per-symbol ``API`` concepts for large files.
        api_min_lines: Minimum source line count for API concepts.
        api_max_per_file: Cap on per-symbol concepts per source file.
        on_change: Optional callback invoked with each generate report.
    """
    root = git_root(repo)
    previous: str | None = None
    while True:
        current = fingerprint(
            root,
            excludes=excludes,
            includes=includes,
            use_gitignore=use_gitignore,
        )
        if current != previous:
            report = generate(
                root,
                output=output,
                incremental=True,
                jobs=jobs,
                excludes=excludes,
                includes=includes,
                use_gitignore=use_gitignore,
                api_concepts=api_concepts,
                api_min_lines=api_min_lines,
                api_max_per_file=api_max_per_file,
            )
            if on_change is not None:
                on_change(report)
            if not quiet:
                print(
                    f"sync: written={len(report.written)} "
                    f"unchanged={len(report.unchanged)} pruned={len(report.pruned)} "
                    f"skipped={len(report.skipped)}"
                )
                if verbose:
                    for path in report.skipped:
                        print(f"skipped: {path}")
            previous = current
        if once:
            return
        time.sleep(max(interval, 0.1))


__all__ = ["fingerprint", "watch"]
```
