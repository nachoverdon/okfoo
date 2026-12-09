---
type: Source
title: generate.py
description: Source file src/okfoo/generate.py (python).
resource: /src/okfoo/generate.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:10:16+00:00'
sources:
- id: source
  resource: /src/okfoo/generate.py
  title: src/okfoo/generate.py
  last_modified: '2026-12-09T22:10:16+00:00'
x-okfoo-source-hash: 22761001a19937dad0121607be6e7027436cda4234b648d834992322dbdda371
okf_id: okf_ecbb7cb2b1cdc837988c3daedf003478
---

# Overview

Auto-generated concept for `src/okfoo/generate.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/generate.py` |
| Bytes | 26793 |
| Lines | 860 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_read_excerpt` | 160 |
| class | `SourceFile` | 190 |
| class | `GenerateReport` | 203 |
| method | `GenerateReport.changed` | 213 |
| function | `_git` | 224 |
| function | `git_root` | 240 |
| function | `git_head` | 248 |
| function | `git_changed_files` | 254 |
| function | `_is_excluded` | 280 |
| function | `_is_hidden` | 292 |
| function | `classify` | 298 |
| function | `_python_symbols` | 345 |
| function | `extract_symbols` | 367 |
| function | `scan_files` | 405 |
| function | `concept_path_for` | 497 |
| function | `render_source_concept` | 503 |
| function | `load_state` | 578 |
| function | `save_state` | 593 |
| function | `generate` | 607 |
| function | `prune_orphans` | 747 |
| function | `install_hook` | 789 |
| function | `uninstall_hook` | 828 |

## Content

Excerpt of `src/okfoo/generate.py` (captured at generation).

```python
"""Generate an OKF bundle from a Git repository.

Ported from ``superops-team/okf``'s automatic Git scanning, simplified to a
deterministic, dependency-free Python implementation:

* walk the working tree (or a set of changed paths),
* classify each source/document file into a concept type,
* emit one Markdown concept per file under ``.okf/knowledge``,
* track state in ``.okf/state.json`` for incremental sync, and
* optionally install a ``post-commit`` Git hook.

The generator never touches author-owned concepts: emitted files carry
``generated.by: okfoo/scanner`` and are pruned only when they are still
marked as generated.
"""

from __future__ import annotations

import ast
import hashlib
import json
import os
import re
import subprocess
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath
from typing import Any

from beartype import beartype

from okfoo.parser import new_concept, parse_concept, serialize_concept

DEFAULT_OUTPUT = Path(".okf/knowledge")
DEFAULT_STATE = Path(".okf/state.json")
GENERATOR_ACTOR = "okfoo/scanner"
GENERATOR_MARKER = "okfoo/scanner"

#: Directories never scanned.
DEFAULT_EXCLUDES: tuple[str, ...] = (
    ".git",
    ".hg",
    ".svn",
    ".okf",
    ".ignored",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".mypy_cache",
    ".ruff_cache",
    ".pytest_cache",
    "dist",
    "build",
    "target",
    ".idea",
    ".vscode",
)

#: Extensions never scanned (binaries, media, archives).
_BINARY_EXTENSIONS: frozenset[str] = frozenset(
    {
        ".png",
        ".jpg",
        ".jpeg",
        ".gif",
        ".bmp",
        ".ico",
        ".webp",
        ".svg",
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
        ".mov",
        ".avi",
        ".mkv",
        ".wav",
        ".ogg",
        ".woff",
        ".woff2",
        ".ttf",
        ".otf",
        ".eot",
        ".pyc",
        ".pyo",
        ".class",
        ".jar",
        ".war",
        ".so",
        ".dylib",
        ".dll",
        ".exe",
        ".bin",
        ".o",
        ".a",
        ".lock",
        ".sum",
    }
)

#: Extension -> (concept type, language tag).
_LANGUAGES: dict[str, tuple[str, str]] = {
    ".py": ("Source", "python"),
    ".go": ("Source", "go"),
    ".rs": ("Source", "rust"),
    ".rb": ("Source", "ruby"),
    ".java": ("Source", "java"),
    ".kt": ("Source", "kotlin"),
    ".scala": ("Source", "scala"),
    ".c": ("Source", "c"),
    ".h": ("Source", "c"),
    ".cc": ("Source", "cpp"),
```
