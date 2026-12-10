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
  at: '2026-12-10T10:30:59+00:00'
sources:
- id: source
  resource: /src/okfoo/generate.py
  title: src/okfoo/generate.py
  last_modified: '2026-12-10T10:30:59+00:00'
x-okfoo-source-hash: 5ae7e5698ea9c112828adb697093eec4421b907d22bba7aa841e4bdd4f239230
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
| Bytes | 36012 |
| Lines | 1128 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_read_excerpt` | 165 |
| class | `SourceFile` | 186 |
| class | `GenerateReport` | 199 |
| method | `GenerateReport.changed` | 209 |
| function | `_git` | 220 |
| function | `git_root` | 236 |
| function | `git_head` | 244 |
| function | `git_changed_files` | 250 |
| function | `_is_excluded` | 276 |
| function | `_is_hidden` | 288 |
| function | `classify` | 294 |
| function | `_python_symbols` | 341 |
| function | `extract_symbols` | 363 |
| class | `DocComment` | 401 |
| function | `_python_docs` | 427 |
| function | `_go_docs` | 473 |
| function | `_block_docs` | 507 |
| function | `_rust_docs` | 545 |
| function | `extract_documentation` | 579 |
| function | `scan_files` | 609 |
| function | `concept_path_for` | 717 |
| function | `render_source_concept` | 723 |
| function | `load_state` | 824 |
| function | `save_state` | 839 |
| function | `generate` | 853 |
| function | `prune_orphans` | 1013 |
| function | `install_hook` | 1055 |
| function | `uninstall_hook` | 1094 |

## API Documentation

````text
[module] generate

Generate an OKF bundle from a Git repository.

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

[function] _read_excerpt

Read a bounded, searchable excerpt of a source file.

``max_lines <= 0`` means no line limit. The result is truncated at
``max_chars`` so the generated concept stays bounded even for large files.

[class] SourceFile

A scanned repository file.

[class] GenerateReport

Outcome of a generation/sync run.

[method] GenerateReport.changed

Return True when at least one file was written or pruned.

[function] git_root

Return the Git work-tree root for ``start``, or ``start`` itself.

[function] git_head

Return the current commit SHA, or None outside a Git repository.

[function] git_changed_files

List files changed since ``since``.

Args:
    repo: Git work-tree root.
    since: Base commit, or None to list every tracked file.

Returns:
    Absolute paths, or None when Git is unavailable (caller should fall
    back to a full scan).

[function] _is_hidden

Return True when any path component starts with ``.``.

[function] classify

Return ``(concept_type, language)`` for a file extension.

[function] extract_symbols

Extract named symbols from a source file (best effort).

Python uses :mod:`ast`; Go, Rust, JS/TS and Java use conservative line
regexes. Unknown extensions return an empty list.

Args:
    path: Source file.
    max_symbols: Cap on returned symbols.

Returns:
    ``(kind, name, line)`` tuples in file order.

[class] DocComment

A documentation comment extracted from a source file.

[function] extract_documentation

Extract doc comments from a source file (best effort).

Python uses docstrings (module/class/function/method). Go reads adjacent
``//`` blocks, JSDoc/Javadoc/KDoc read ``/** ... */`` blocks, and Rust
reads adjacent ``///`` lines.

Args:
    path: Source file.
    max_docs: Cap on returned documentation entries.
    max_chars: Per-entry character cap.

Returns:
    Documentation entries in file order.

[function] scan_files

Scan repository files into :class:`SourceFile` records.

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

[function] concept_path_for

Return the concept file path mirroring a source file.

[function] render_source_concept

Render the generated concept for one source file.

A bounded excerpt of the file is embedded under ``## Content`` so lexical
search can match the file's actual text, not only its metadata. An existing
``okf_id`` is carried over so identity survives regeneration, and the
source content hash lets a fresh clone preserve ``generated.at`` when the
source has not changed.

[function] load_state

Load the incremental state file, returning an empty state if absent.

[function] save_state

Write the incremental state file atomically.

[function] generate

Generate or incrementally update a knowledge bundle from ``repo``.

Args:
    repo: Repository root.
    output: Bundle output directory (relative paths resolve under ``repo``).
    state_path: Incremental state file (relative to ``repo``).
    incremental: Only rescan files changed since the last run.
    dry_run: Compute the plan without writing anything.
    excludes: Directories/patterns to skip.
    max_files: Hard cap on emitted files.
    max_bytes: Per-file size cap.
    jobs: Worker threads (0 = CPU count, 1 = sequential).

Returns:
    A :class:`GenerateReport`.

[function] prune_orphans

Remove generated concepts whose source file no longer exists.

Only concepts whose ``generated.by`` starts with ``okfoo/`` are
candidates; author-owned files are never removed.

[function] install_hook

Install a Git hook that refreshes the bundle after each commit.

Args:
    repo: Repository root.
    hook_type: ``post-commit`` or ``pre-commit``.

Returns:
    The hook path written.

Raises:
    FileNotFoundError: If ``repo`` is not a Git repository.

[function] uninstall_hook

Remove a hook previously installed by :func:`install_hook`.
````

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
    "site",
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


@dataclass(frozen=True)
class DocComment:
    """A documentation comment extracted from a source file."""

    kind: str
    name: str
    line: int
    text: str


_DOC_BLOCK_RE = re.compile(r"/\*\*(.*?)\*/", re.DOTALL)
_DECL_RE = re.compile(
    r"^\s*(?:export\s+)?(?:default\s+)?"
    r"(?:(?:public|private|protected|static|final|abstract|synchronized|"
    r"async|readonly|open|internal|data|sealed|suspend|override)\s+)*"
    r"(?P<kind>class|interface|enum|record|function|def|const|let|var|fn|"
    r"struct|trait|type)\s+"
    r"(?P<name>[A-Za-z_$][\w$]*)"
)
_METHOD_RE = re.compile(
    r"^\s*(?:(?:public|private|protected|static|final|abstract|synchronized|"
    r"native|default|async|override|open|suspend)\s+)*"
    r"[\w<>\[\], ?.]+\s+(?P<name>[A-Za-z_]\w*)\s*\("
)


@beartype
def _python_docs(path: Path, *, max_docs: int, max_chars: int) -> list[DocComment]:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
    except (OSError, SyntaxError, ValueError):
        return []
    docs: list[DocComment] = []
    module_doc = ast.get_docstring(tree, clean=True)
    if module_doc:
        docs.append(DocComment("module", path.stem, 1, module_doc[:max_chars]))

    def visit(node: ast.AST, prefix: str = "") -> None:
        for child in getattr(node, "body", []):
            if len(docs) >= max_docs:
                return
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                doc = ast.get_docstring(child, clean=True)
                if doc:
                    kind = "method" if prefix else "function"
                    docs.append(
                        DocComment(
                            kind,
                            f"{prefix}{child.name}",
                            child.lineno,
                            doc[:max_chars],
                        )
                    )
            elif isinstance(child, ast.ClassDef):
                doc = ast.get_docstring(child, clean=True)
                if doc:
                    docs.append(
                        DocComment(
                            "class",
                            f"{prefix}{child.name}",
                            child.lineno,
                            doc[:max_chars],
                        )
                    )
                visit(child, prefix=f"{prefix}{child.name}.")
            elif isinstance(child, (ast.If, ast.Try, ast.With, ast.For, ast.While)):
                visit(child, prefix=prefix)

    visit(tree)
    return docs[:max_docs]


@beartype
def _go_docs(path: Path, *, max_docs: int, max_chars: int) -> list[DocComment]:
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []
    docs: list[DocComment] = []
    for index, line in enumerate(lines):
        match = re.match(r"^func\s+(?:\([^)]*\)\s*)?([A-Za-z_]\w*)", line)
        kind = "function"
        if not match:
            match = re.match(r"^type\s+([A-Za-z_]\w*)", line)
            kind = "type"
        if not match:
            continue
        block: list[str] = []
        cursor = index - 1
        while cursor >= 0 and lines[cursor].lstrip().startswith("//"):
            text = lines[cursor].strip()[2:].strip()
            if text.startswith(("go:", "+build", "line ")):
                break
            block.insert(0, text)
            cursor -= 1
        if block:
            docs.append(
                DocComment(
                    kind, match.group(1), index + 1, "\n".join(block)[:max_chars]
                )
            )
```
