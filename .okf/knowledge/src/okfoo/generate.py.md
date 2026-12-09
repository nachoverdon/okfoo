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
  at: '2026-12-09T23:24:25+00:00'
sources:
- id: source
  resource: /src/okfoo/generate.py
  title: src/okfoo/generate.py
  last_modified: '2026-12-09T23:24:25+00:00'
x-okfoo-source-hash: bbb20556b2e689b317d2fd90643e59f5d3b35286124bbcb67f53315583f2ed9c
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
| Bytes | 27923 |
| Lines | 889 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_read_excerpt` | 164 |
| class | `SourceFile` | 185 |
| class | `GenerateReport` | 198 |
| method | `GenerateReport.changed` | 208 |
| function | `_git` | 219 |
| function | `git_root` | 235 |
| function | `git_head` | 243 |
| function | `git_changed_files` | 249 |
| function | `_is_excluded` | 275 |
| function | `_is_hidden` | 287 |
| function | `classify` | 293 |
| function | `_python_symbols` | 340 |
| function | `extract_symbols` | 362 |
| function | `scan_files` | 400 |
| function | `concept_path_for` | 508 |
| function | `render_source_concept` | 514 |
| function | `load_state` | 594 |
| function | `save_state` | 609 |
| function | `generate` | 623 |
| function | `prune_orphans` | 776 |
| function | `install_hook` | 818 |
| function | `uninstall_hook` | 857 |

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
from concurrent.futures import ThreadPoolExecutor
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
    "benchmarks",
    "examples/golden.example.json",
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
    ".cpp": ("Source", "cpp"),
    ".hpp": ("Source", "cpp"),
    ".cs": ("Source", "csharp"),
    ".php": ("Source", "php"),
    ".swift": ("Source", "swift"),
    ".ts": ("Source", "typescript"),
    ".tsx": ("Source", "typescript"),
    ".js": ("Source", "javascript"),
    ".jsx": ("Source", "javascript"),
    ".mjs": ("Source", "javascript"),
    ".vue": ("Source", "vue"),
    ".svelte": ("Source", "svelte"),
    ".sh": ("Script", "shell"),
    ".bash": ("Script", "shell"),
    ".zsh": ("Script", "shell"),
    ".ps1": ("Script", "powershell"),
    ".sql": ("Query", "sql"),
    ".md": ("Document", "markdown"),
    ".rst": ("Document", "rst"),
    ".txt": ("Document", "text"),
    ".yaml": ("Configuration", "yaml"),
    ".yml": ("Configuration", "yaml"),
    ".toml": ("Configuration", "toml"),
    ".json": ("Configuration", "json"),
    ".ini": ("Configuration", "ini"),
    ".cfg": ("Configuration", "ini"),
    ".xml": ("Configuration", "xml"),
}

#: Default caps so a monorepo cannot explode the bundle.
DEFAULT_MAX_FILES = 5000
DEFAULT_MAX_BYTES = 1_000_000
DEFAULT_MAX_EXCERPT_LINES = 500
DEFAULT_MAX_EXCERPT_CHARS = 20_000
DOCUMENT_MAX_EXCERPT_CHARS = 200_000

_STATE_VERSION = 1


@beartype
def _read_excerpt(
    path: Path,
    *,
    max_lines: int = DEFAULT_MAX_EXCERPT_LINES,
    max_chars: int = DEFAULT_MAX_EXCERPT_CHARS,
) -> str:
    """Read a bounded, searchable excerpt of a source file.

    ``max_lines <= 0`` means no line limit. The result is truncated at
    ``max_chars`` so the generated concept stays bounded even for large files.
    """
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    if max_lines > 0:
        text = "\n".join(text.splitlines()[:max_lines])
    return text[:max_chars].rstrip("\n")


@dataclass(frozen=True)
class SourceFile:
    """A scanned repository file."""

    path: Path
    relative: PurePosixPath
    concept_type: str
    language: str
    size: int
    lines: int
    content_hash: str = ""


@dataclass
class GenerateReport:
    """Outcome of a generation/sync run."""

    written: list[Path] = field(default_factory=list)
    unchanged: list[Path] = field(default_factory=list)
    pruned: list[Path] = field(default_factory=list)
    skipped: list[Path] = field(default_factory=list)
    commit: str | None = None

    @property
    def changed(self) -> bool:
        """Return True when at least one file was written or pruned."""
        return bool(self.written or self.pruned)


# ---------------------------------------------------------------------------
# Git helpers
# ---------------------------------------------------------------------------


@beartype
def _git(repo: Path, *args: str) -> str | None:
    try:
        result = subprocess.run(
            ["git", "-C", str(repo), *args],
            capture_output=True,
            text=True,
            check=False,
        )
    except (OSError, ValueError):
        return None
    if result.returncode != 0:
        return None
    return result.stdout.strip()


@beartype
def git_root(start: Path) -> Path:
    """Return the Git work-tree root for ``start``, or ``start`` itself."""
    resolved = start.resolve()
    toplevel = _git(resolved, "rev-parse", "--show-toplevel")
    return Path(toplevel) if toplevel else resolved


@beartype
def git_head(repo: Path) -> str | None:
    """Return the current commit SHA, or None outside a Git repository."""
    return _git(repo, "rev-parse", "HEAD")


@beartype
def git_changed_files(repo: Path, since: str | None) -> list[Path] | None:
    """List files changed since ``since``.

    Args:
        repo: Git work-tree root.
        since: Base commit, or None to list every tracked file.

    Returns:
        Absolute paths, or None when Git is unavailable (caller should fall
        back to a full scan).
    """
    if since:
        output = _git(repo, "diff", "--name-only", "--diff-filter=ACMR", since, "HEAD")
    else:
        output = _git(repo, "ls-files")
    if output is None:
        return None
    return [repo / line for line in output.splitlines() if line.strip()]


# ---------------------------------------------------------------------------
# Scanning
# ---------------------------------------------------------------------------


@beartype
def _is_excluded(relative: PurePosixPath, excludes: Iterable[str]) -> bool:
    parts = relative.parts
    for pattern in excludes:
        if "/" in pattern:
            if relative.match(pattern):
                return True
        elif pattern in parts:
            return True
    return False


@beartype
def _is_hidden(relative: PurePosixPath) -> bool:
    """Return True when any path component starts with ``.``."""
    return any(part.startswith(".") for part in relative.parts)


@beartype
def classify(path: Path) -> tuple[str, str]:
    """Return ``(concept_type, language)`` for a file extension."""
    return _LANGUAGES.get(path.suffix.lower(), ("File", "unknown"))


_SYMBOL_PATTERNS: dict[str, tuple[tuple[re.Pattern[str], str], ...]] = {
    ".go": (
        (re.compile(r"^func\s+(?:\([^)]*\)\s*)?([A-Za-z_]\w*)"), "function"),
        (re.compile(r"^type\s+([A-Za-z_]\w*)\s+struct"), "struct"),
        (re.compile(r"^type\s+([A-Za-z_]\w*)\s+interface"), "interface"),
    ),
    ".rs": (
        (re.compile(r"^\s*(?:pub\s+)?(?:async\s+)?fn\s+([A-Za-z_]\w*)"), "function"),
        (re.compile(r"^\s*(?:pub\s+)?(?:struct|enum|trait)\s+([A-Za-z_]\w*)"), "type"),
    ),
    ".js": (
        (
            re.compile(r"^\s*(?:export\s+)?(?:async\s+)?function\s+([A-Za-z_$]\w*)"),
            "function",
        ),
        (
            re.compile(r"^\s*(?:export\s+)?(?:default\s+)?class\s+([A-Za-z_$]\w*)"),
            "class",
        ),
        (
            re.compile(
                r"^\s*(?:export\s+)?(?:const|let|var)\s+([A-Za-z_$]\w*)\s*=\s*(?:async\s*)?\("
            ),
            "function",
        ),
    ),
    ".java": (
        (re.compile(r"\b(?:class|interface|enum|record)\s+([A-Za-z_]\w*)"), "class"),
        (
            re.compile(
                r"^\s*(?:public|private|protected)\s+[\w<>\[\]]+\s+([A-Za-z_]\w*)\s*\("
            ),
            "method",
        ),
    ),
}
_SYMBOL_PATTERNS[".jsx"] = _SYMBOL_PATTERNS[".js"]
_SYMBOL_PATTERNS[".ts"] = _SYMBOL_PATTERNS[".js"]
_SYMBOL_PATTERNS[".tsx"] = _SYMBOL_PATTERNS[".js"]


@beartype
def _python_symbols(path: Path, *, max_symbols: int) -> list[tuple[str, str, int]]:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
    except (OSError, SyntaxError, ValueError):
        return []
    symbols: list[tuple[str, str, int]] = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            symbols.append(("function", node.name, node.lineno))
        elif isinstance(node, ast.ClassDef):
            symbols.append(("class", node.name, node.lineno))
            for child in node.body:
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    symbols.append(
                        ("method", f"{node.name}.{child.name}", child.lineno)
                    )
        if len(symbols) >= max_symbols:
            break
    return symbols[:max_symbols]


@beartype
def extract_symbols(
    path: Path, *, max_symbols: int = 200
) -> list[tuple[str, str, int]]:
    """Extract named symbols from a source file (best effort).

    Python uses :mod:`ast`; Go, Rust, JS/TS and Java use conservative line
    regexes. Unknown extensions return an empty list.

    Args:
        path: Source file.
        max_symbols: Cap on returned symbols.

    Returns:
        ``(kind, name, line)`` tuples in file order.
    """
    suffix = path.suffix.lower()
    if suffix == ".py":
        return _python_symbols(path, max_symbols=max_symbols)
    patterns = _SYMBOL_PATTERNS.get(suffix)
    if not patterns:
        return []
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []
    symbols: list[tuple[str, str, int]] = []
    for number, line in enumerate(lines, start=1):
        for pattern, kind in patterns:
            match = pattern.search(line)
            if match:
                symbols.append((kind, match.group(1), number))
                break
        if len(symbols) >= max_symbols:
            break
    return symbols[:max_symbols]


@beartype
def scan_files(
    repo: Path,
    *,
    paths: Iterable[Path] | None = None,
    excludes: Iterable[str] = DEFAULT_EXCLUDES,
    max_files: int = DEFAULT_MAX_FILES,
    max_bytes: int = DEFAULT_MAX_BYTES,
    include_dot: bool = False,
    jobs: int = 0,
) -> tuple[list[SourceFile], list[Path]]:
    """Scan repository files into :class:`SourceFile` records.

    Args:
        repo: Repository root.
        paths: Restrict the scan to these absolute paths (incremental mode).
        excludes: Path components or glob patterns to skip.
        max_files: Hard cap on emitted files.
        max_bytes: Per-file size cap.
        include_dot: Include dot-paths (hidden files/directories).
        jobs: Worker threads (0 = CPU count, 1 = sequential).

    Returns:
        ``(source_files, skipped)``.
    """
    root = repo.resolve()
    excludes = tuple(excludes)
    candidates: list[Path]
    if paths is not None:
        candidates = [
            p
            for p in paths
            if p.suffix != ".md" or p.name not in {"index.md", "log.md"}
        ]
    else:
        candidates = []
        for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
            current = Path(dirpath)
            dirnames[:] = [
                d
                for d in dirnames
                if d not in excludes and (include_dot or not d.startswith("."))
            ]
            candidates.extend(current / name for name in filenames)

    skipped: list[Path] = []
    seen: set[PurePosixPath] = set()
    unique: list[Path] = []
    for candidate in sorted(candidates):
        resolved = candidate.resolve()
        try:
            relative = PurePosixPath(resolved.relative_to(root).as_posix())
        except ValueError:
            skipped.append(candidate)
            continue
        if relative in seen:
            continue
        seen.add(relative)
        if not include_dot and _is_hidden(relative):
            continue
        if _is_excluded(relative, excludes):
            continue
        if resolved.suffix.lower() in _BINARY_EXTENSIONS:
            continue
        unique.append(candidate)

    def _process(candidate: Path) -> SourceFile | Path:
        resolved = candidate.resolve()
        try:
            relative = PurePosixPath(resolved.relative_to(root).as_posix())
            stat = resolved.stat()
        except (OSError, ValueError):
            return candidate
        if not resolved.is_file() or stat.st_size > max_bytes:
            return candidate
        concept_type, language = classify(resolved)
        try:
            text = resolved.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return candidate
        return SourceFile(
            path=resolved,
            relative=relative,
            concept_type=concept_type,
            language=language,
            size=stat.st_size,
            lines=text.count("\n") + (1 if text and not text.endswith("\n") else 0),
            content_hash=hashlib.sha256(text.encode("utf-8")).hexdigest(),
        )

    workers = max(1, jobs or (os.cpu_count() or 1))
    if workers == 1:
        results: list[SourceFile | Path] = [_process(c) for c in unique]
    else:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(_process, unique))

    sources: list[SourceFile] = []
    for result in results:
        if isinstance(result, SourceFile):
            sources.append(result)
        else:
```
