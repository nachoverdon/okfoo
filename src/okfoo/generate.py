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
BINARY_SNIFF_BYTES = 8192
API_CONCEPT_TYPE = "API"
DEFAULT_API_MIN_LINES = 400
DEFAULT_API_MAX_PER_FILE = 20
API_SNIPPET_LINES = 24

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


_GLOB_CHARS = frozenset("*?[")


@beartype
def _normalize_pattern(pattern: str) -> str:
    """Normalize an exclude/include pattern for POSIX-path matching."""
    value = pattern.strip().replace("\\", "/")
    while value.startswith("./"):
        value = value[2:]
    return value.strip("/")


@beartype
def _matches_pattern(relative: PurePosixPath, pattern: str) -> bool:
    """Return True when a repo-relative path matches one pattern.

    Bare names match any path component (``vendor``); paths match themselves
    and their descendants (``vendor/submodule``); globs use
    :meth:`PurePosixPath.match` (``*.log``, ``vendor/**``).
    """
    normalized = _normalize_pattern(pattern)
    if not normalized:
        return False
    text = relative.as_posix()
    if normalized.endswith("/**"):
        base = normalized[:-3]
        if text == base or text.startswith(base + "/"):
            return True
    if any(char in normalized for char in _GLOB_CHARS):
        return relative.match(normalized)
    if "/" in normalized:
        return text == normalized or text.startswith(normalized + "/")
    return normalized in relative.parts


@beartype
def _matches_any(relative: PurePosixPath, patterns: Iterable[str]) -> bool:
    return any(_matches_pattern(relative, pattern) for pattern in patterns)


@beartype
def _is_excluded(relative: PurePosixPath, excludes: Iterable[str]) -> bool:
    return _matches_any(relative, excludes)


@beartype
def _is_included(relative: PurePosixPath, includes: Iterable[str]) -> bool:
    return _matches_any(relative, includes)


@beartype
def _include_could_match_under(
    relative: PurePosixPath, includes: Iterable[str]
) -> bool:
    """Return True when an include could select a path below ``relative``.

    Used to avoid pruning a directory that contains an explicitly included
    file, even when the directory itself is excluded.
    """
    text = relative.as_posix()
    for raw in includes:
        pattern = _normalize_pattern(raw)
        if not pattern:
            continue
        if _matches_pattern(relative, pattern):
            return True
        prefix = re.split(r"[*?\[]", pattern, maxsplit=1)[0].rstrip("/")
        if not prefix:
            return True
        if (
            prefix == text
            or prefix.startswith(text + "/")
            or text.startswith(prefix + "/")
        ):
            return True
    return False


@beartype
def _git_listed_files(repo: Path) -> list[Path] | None:
    """List tracked and untracked-but-not-ignored files via Git.

    Returns None when Git is unavailable, ``repo`` is not a work tree, or the
    command fails, so callers can fall back to a filesystem walk.
    """
    try:
        result = subprocess.run(
            [
                "git",
                "-C",
                str(repo),
                "ls-files",
                "-z",
                "--cached",
                "--others",
                "--exclude-standard",
            ],
            capture_output=True,
            check=False,
        )
    except (OSError, ValueError):
        return None
    if result.returncode != 0:
        return None
    text = result.stdout.decode("utf-8", errors="surrogateescape")
    return [repo / name for name in text.split("\0") if name]


@beartype
def _expand_includes(root: Path, includes: Iterable[str]) -> list[Path]:
    """Expand explicit include paths/globs, even when Git ignores them."""
    result: list[Path] = []
    for raw in includes:
        pattern = _normalize_pattern(raw)
        if not pattern:
            continue
        try:
            matches = sorted(root.glob(pattern))
        except (OSError, ValueError):
            continue
        for match in matches:
            try:
                relative = PurePosixPath(match.resolve().relative_to(root).as_posix())
            except (OSError, ValueError):
                continue
            if relative.parts and relative.parts[0] == ".git":
                continue
            if match.is_dir():
                for dirpath, dirnames, filenames in os.walk(match, followlinks=False):
                    dirnames[:] = [name for name in dirnames if name != ".git"]
                    result.extend(Path(dirpath) / name for name in filenames)
            elif match.is_file():
                result.append(match)
    return result


@beartype
def _candidate_files(
    repo: Path,
    *,
    excludes: Iterable[str] = DEFAULT_EXCLUDES,
    includes: Iterable[str] = (),
    use_gitignore: bool = True,
    include_dot: bool = False,
) -> list[Path]:
    """Return candidate source files without reading their contents.

    In a Git work tree, tracked files and untracked files allowed by
    ``.gitignore`` are listed by Git. Explicit includes are added even when
    ignored. Outside Git, a filesystem walk is used. Hidden and excluded paths
    are filtered unless explicitly included.
    """
    root = repo.resolve()
    excludes = tuple(excludes)
    includes = tuple(includes)
    listed = _git_listed_files(root) if use_gitignore else None
    if listed is not None:
        candidates = [*listed, *_expand_includes(root, includes)]
    else:
        candidates = []
        for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
            current = Path(dirpath)
            try:
                relative_dir = PurePosixPath(
                    current.resolve().relative_to(root).as_posix()
                )
            except (OSError, ValueError):
                continue
            kept: list[str] = []
            for name in dirnames:
                relative = relative_dir / name
                included_below = _include_could_match_under(relative, includes)
                if not include_dot and name.startswith(".") and not included_below:
                    continue
                if _is_excluded(relative, excludes) and not included_below:
                    continue
                kept.append(name)
            dirnames[:] = kept
            candidates.extend(current / name for name in filenames)

    selected: list[Path] = []
    seen: set[PurePosixPath] = set()
    for candidate in sorted(candidates):
        try:
            relative = PurePosixPath(candidate.resolve().relative_to(root).as_posix())
        except (OSError, ValueError):
            continue
        if relative in seen:
            continue
        seen.add(relative)
        if relative.parts and relative.parts[0] == ".git":
            continue
        included = _is_included(relative, includes)
        if not include_dot and _is_hidden(relative) and not included:
            continue
        if _is_excluded(relative, excludes) and not included:
            continue
        selected.append(candidate)
    return selected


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
            if len(docs) >= max_docs:
                break
    return docs


@beartype
def _block_docs(path: Path, *, max_docs: int, max_chars: int) -> list[DocComment]:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    docs: list[DocComment] = []
    for match in _DOC_BLOCK_RE.finditer(text):
        body = "\n".join(
            re.sub(r"^\s*\* ?", "", line)
            for line in match.group(1).strip().splitlines()
        ).strip()
        if not body:
            continue
        line = text[: match.start()].count("\n") + 1
        tail = text[match.end() :]
        kind = ""
        name = ""
        for candidate in tail.splitlines()[:8]:
            if not candidate.strip():
                continue
            decl = _DECL_RE.search(candidate)
            if decl:
                kind = decl.group("kind")
                name = decl.group("name")
                break
            method = _METHOD_RE.search(candidate)
            if method:
                kind = "method"
                name = method.group("name")
                break
        if kind and name:
            docs.append(DocComment(kind, name, line, body[:max_chars]))
            if len(docs) >= max_docs:
                break
    return docs


@beartype
def _rust_docs(path: Path, *, max_docs: int, max_chars: int) -> list[DocComment]:
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []
    docs: list[DocComment] = []
    for index, line in enumerate(lines):
        match = re.match(
            r"^\s*(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?"
            r"(fn|struct|enum|trait|impl)\s+([A-Za-z_]\w*)",
            line,
        )
        if not match:
            continue
        block: list[str] = []
        cursor = index - 1
        while cursor >= 0 and lines[cursor].lstrip().startswith("///"):
            block.insert(0, lines[cursor].lstrip()[3:].strip())
            cursor -= 1
        if block:
            docs.append(
                DocComment(
                    match.group(1),
                    match.group(2),
                    index + 1,
                    "\n".join(block)[:max_chars],
                )
            )
            if len(docs) >= max_docs:
                break
    return docs


@beartype
def extract_documentation(
    path: Path, *, max_docs: int = 100, max_chars: int = 1000
) -> list[DocComment]:
    """Extract doc comments from a source file (best effort).

    Python uses docstrings (module/class/function/method). Go reads adjacent
    ``//`` blocks, JSDoc/Javadoc/KDoc read ``/** ... */`` blocks, and Rust
    reads adjacent ``///`` lines.

    Args:
        path: Source file.
        max_docs: Cap on returned documentation entries.
        max_chars: Per-entry character cap.

    Returns:
        Documentation entries in file order.
    """
    suffix = path.suffix.lower()
    if suffix == ".py":
        return _python_docs(path, max_docs=max_docs, max_chars=max_chars)
    if suffix == ".go":
        return _go_docs(path, max_docs=max_docs, max_chars=max_chars)
    if suffix in {".js", ".jsx", ".ts", ".tsx", ".java", ".kt", ".scala"}:
        return _block_docs(path, max_docs=max_docs, max_chars=max_chars)
    if suffix == ".rs":
        return _rust_docs(path, max_docs=max_docs, max_chars=max_chars)
    return []


@dataclass(frozen=True)
class ApiSymbol:
    """A symbol that can become a per-symbol ``API`` concept."""

    kind: str
    name: str
    line: int
    documentation: DocComment | None = None


@beartype
def _is_private_symbol(name: str) -> bool:
    """Return True for names that are conventionally private."""
    return name.rsplit(".", 1)[-1].startswith("_")


@beartype
def extract_api_symbols(
    path: Path, *, max_symbols: int = DEFAULT_API_MAX_PER_FILE
) -> list[ApiSymbol]:
    """Extract public symbols and match them to their documentation.

    Doc comments are matched by symbol name, which is how GoDoc, JSDoc and
    Javadoc blocks line up with declarations. Python's ``Class.method`` names
    match the equivalent docstring names. Private (``_``-prefixed) names are
    skipped.

    Args:
        path: Source file.
        max_symbols: Cap on returned symbols.

    Returns:
        Symbols in file order, with documentation when one was found.
    """
    docs: dict[str, DocComment] = {}
    for doc in extract_documentation(path):
        docs.setdefault(doc.name, doc)
    symbols: list[ApiSymbol] = []
    for kind, name, line in extract_symbols(path):
        if _is_private_symbol(name):
            continue
        symbols.append(ApiSymbol(kind, name, line, docs.get(name)))
        if len(symbols) >= max_symbols:
            break
    return symbols


@beartype
def _symbol_slug(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug[:60].rstrip("-") or "symbol"


@beartype
def api_concept_path_for(output: Path, source: SourceFile, symbol: ApiSymbol) -> Path:
    """Return the deterministic concept path for one API symbol."""
    filename = (
        f"{source.relative.name}--{symbol.line:04d}-{_symbol_slug(symbol.name)}.md"
    )
    return output / "api" / source.relative.parent / filename


@beartype
def _symbol_snippet(
    path: Path, line: int, *, max_lines: int = API_SNIPPET_LINES
) -> str:
    """Read a bounded source excerpt starting at ``line`` (1-based)."""
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return ""
    start = max(0, line - 1)
    return "\n".join(lines[start : start + max_lines]).rstrip()


@beartype
def _fenced(text: str, language: str = "") -> str:
    """Wrap ``text`` in a fence longer than any run of backticks it contains."""
    longest = max((len(match) for match in re.findall(r"`+", text)), default=0)
    fence = "`" * max(3, longest + 1)
    return f"{fence}{language}\n{text}\n{fence}\n"


@beartype
def render_api_concept(
    source: SourceFile,
    symbol: ApiSymbol,
    *,
    generated_at: str | None = None,
    snippet: str | None = None,
    okf_id: str | None = None,
    source_hash: str | None = None,
) -> str:
    """Render one per-symbol ``API`` concept.

    The concept carries the symbol kind and location, its extracted
    documentation (when available), a bounded source snippet, and provenance
    back to the source file. It is intentionally smaller than the file
    concept so a search hit points at a single function or type.

    Args:
        source: Scanned source file containing the symbol.
        symbol: Symbol to render.
        generated_at: Timestamp to reuse; defaults to now.
        snippet: Precomputed source excerpt (read from the file when None).
        okf_id: Existing stable identity to preserve.
        source_hash: Source content hash for freshness checks.

    Returns:
        Serialized Markdown concept.
    """
    stamp = generated_at or datetime.now(UTC).replace(microsecond=0).isoformat()
    relative = source.relative.as_posix()
    body = (
        f"# Overview\n\n"
        f"`{symbol.kind}` `{symbol.name}` from `{relative}` "
        f"(line {symbol.line}).\n"
    )
    documentation = (
        symbol.documentation.text.strip() if symbol.documentation is not None else ""
    )
    if documentation:
        body += f"\n## Documentation\n\n{_fenced(documentation, 'text')}"
    if snippet is None:
        snippet = _symbol_snippet(source.path, symbol.line)
    if snippet:
        language = source.language if source.language != "unknown" else ""
        body += f"\n## Source\n\n{_fenced(snippet, language)}"
    first_line = documentation.splitlines()[0].strip() if documentation else ""
    description = first_line[:160] or (
        f"{symbol.kind} `{symbol.name}` from {relative} ({source.language})."
    )
    concept = new_concept(
        concept_type=API_CONCEPT_TYPE,
        title=symbol.name,
        description=description,
        resource=f"/{relative}#{symbol.name}",
        tags=(source.language, "api", symbol.kind),
        body=body,
    )
    concept.frontmatter["generated"] = {"by": GENERATOR_ACTOR, "at": stamp}
    concept.frontmatter["sources"] = [
        {
            "id": "source",
            "resource": f"/{relative}",
            "title": relative,
            "last_modified": stamp,
        }
    ]
    concept.frontmatter["x-okfoo-api-source"] = relative
    concept.frontmatter["x-okfoo-api-symbol"] = symbol.name
    if source_hash:
        concept.frontmatter["x-okfoo-source-hash"] = source_hash
    if okf_id:
        concept.frontmatter["okf_id"] = okf_id
    return serialize_concept(concept)


@beartype
def scan_files(
    repo: Path,
    *,
    paths: Iterable[Path] | None = None,
    excludes: Iterable[str] = DEFAULT_EXCLUDES,
    includes: Iterable[str] = (),
    use_gitignore: bool = True,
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
        includes: Paths or globs that override gitignore/excludes.
        use_gitignore: In Git work trees, skip ignored untracked files.
        max_files: Hard cap on emitted files.
        max_bytes: Per-file size cap.
        include_dot: Include dot-paths (hidden files/directories).
        jobs: Worker threads (0 = CPU count, 1 = sequential).

    Returns:
        ``(source_files, skipped)``.
    """
    root = repo.resolve()
    excludes = tuple(excludes)
    includes = tuple(includes)
    if paths is not None:
        candidates = [
            p
            for p in paths
            if p.suffix != ".md" or p.name not in {"index.md", "log.md"}
        ]
        candidates.extend(_expand_includes(root, includes))
    else:
        candidates = _candidate_files(
            root,
            excludes=excludes,
            includes=includes,
            use_gitignore=use_gitignore,
            include_dot=include_dot,
        )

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
        if relative.parts and relative.parts[0] == ".git":
            continue
        included = _is_included(relative, includes)
        if not include_dot and _is_hidden(relative) and not included:
            continue
        if _is_excluded(relative, excludes) and not included:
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
        try:
            with resolved.open("rb") as handle:
                sample = handle.read(BINARY_SNIFF_BYTES)
        except OSError:
            return candidate
        if b"\x00" in sample:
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
            skipped.append(result)
        if len(sources) >= max_files:
            break
    return sources, skipped


@beartype
def concept_path_for(output: Path, source: SourceFile) -> Path:
    """Return the concept file path mirroring a source file."""
    return output / f"{source.relative.as_posix()}.md"


@beartype
def render_source_concept(
    source: SourceFile,
    *,
    generated_at: str | None = None,
    excerpt: str | None = None,
    okf_id: str | None = None,
    source_hash: str | None = None,
) -> str:
    """Render the generated concept for one source file.

    A bounded excerpt of the file is embedded under ``## Content`` so lexical
    search can match the file's actual text, not only its metadata. An existing
    ``okf_id`` is carried over so identity survives regeneration, and the
    source content hash lets a fresh clone preserve ``generated.at`` when the
    source has not changed.
    """
    stamp = generated_at or datetime.now(UTC).replace(microsecond=0).isoformat()
    stem = PurePosixPath(source.relative).name
    body = (
        f"# Overview\n\n"
        f"Auto-generated concept for `{source.relative.as_posix()}`.\n\n"
        f"## Metadata\n\n"
        f"| Field | Value |\n"
        f"| --- | --- |\n"
        f"| Type | {source.concept_type} |\n"
        f"| Language | {source.language} |\n"
        f"| Path | `{source.relative.as_posix()}` |\n"
        f"| Bytes | {source.size} |\n"
        f"| Lines | {source.lines} |\n"
    )
    if excerpt is None:
        if source.concept_type == "Document":
            excerpt = _read_excerpt(
                source.path, max_lines=0, max_chars=DOCUMENT_MAX_EXCERPT_CHARS
            )
        else:
            excerpt = _read_excerpt(source.path)
    symbols = extract_symbols(source.path)
    if symbols:
        body += "\n## Symbols\n\n| Kind | Name | Line |\n| --- | --- | --- |\n"
        for kind, name, line in symbols:
            body += f"| {kind} | `{name}` | {line} |\n"
    documentation = extract_documentation(source.path)
    if documentation:
        doc_block = ""
        total_docs = 0
        for doc in documentation:
            text = doc.text.strip()
            if not text:
                continue
            doc_block += f"[{doc.kind}] {doc.name}\n\n{text}\n\n"
            total_docs += len(text)
            if total_docs >= 12000:
                break
        if doc_block:
            longest = max(
                (len(match) for match in re.findall(r"`+", doc_block)), default=0
            )
            fence = "`" * max(4, longest + 1)
            body += (
                f"\n## API Documentation\n\n"
                f"{fence}text\n{doc_block.rstrip()}\n{fence}\n"
            )
    if excerpt:
        fence = "```"
        body += (
            f"\n## Content\n\n"
            f"Excerpt of `{source.relative.as_posix()}` (captured at generation).\n\n"
            f"{fence}{source.language if source.language != 'unknown' else ''}\n"
            f"{excerpt}\n{fence}\n"
        )
    concept = new_concept(
        concept_type=source.concept_type,
        title=stem,
        description=f"{source.concept_type} file {source.relative} ({source.language}).",
        resource=f"/{source.relative.as_posix()}",
        tags=(source.language, source.concept_type.lower()),
        body=body,
    )
    concept.frontmatter["generated"] = {"by": GENERATOR_ACTOR, "at": stamp}
    concept.frontmatter["sources"] = [
        {
            "id": "source",
            "resource": f"/{source.relative.as_posix()}",
            "title": source.relative.as_posix(),
            "last_modified": stamp,
        }
    ]
    if source_hash:
        concept.frontmatter["x-okfoo-source-hash"] = source_hash
    if okf_id:
        concept.frontmatter["okf_id"] = okf_id
    return serialize_concept(concept)


# ---------------------------------------------------------------------------
# State
# ---------------------------------------------------------------------------


@beartype
def load_state(path: Path) -> dict[str, Any]:
    """Load the incremental state file, returning an empty state if absent."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"version": _STATE_VERSION, "last_commit": None, "files": {}}
    if not isinstance(data, dict):
        return {"version": _STATE_VERSION, "last_commit": None, "files": {}}
    data.setdefault("version", _STATE_VERSION)
    data.setdefault("last_commit", None)
    data.setdefault("files", {})
    return data


@beartype
def save_state(path: Path, state: dict[str, Any]) -> None:
    """Write the incremental state file atomically."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(state, indent=2, sort_keys=True), encoding="utf-8")
    tmp.replace(path)


# ---------------------------------------------------------------------------
# Generation
# ---------------------------------------------------------------------------


@beartype
def generate(
    repo: Path,
    *,
    output: Path = DEFAULT_OUTPUT,
    state_path: Path = DEFAULT_STATE,
    incremental: bool = True,
    dry_run: bool = False,
    excludes: Iterable[str] = DEFAULT_EXCLUDES,
    includes: Iterable[str] = (),
    use_gitignore: bool = True,
    max_files: int = DEFAULT_MAX_FILES,
    max_bytes: int = DEFAULT_MAX_BYTES,
    jobs: int = 0,
    api_concepts: bool = False,
    api_min_lines: int = DEFAULT_API_MIN_LINES,
    api_max_per_file: int = DEFAULT_API_MAX_PER_FILE,
) -> GenerateReport:
    """Generate or incrementally update a knowledge bundle from ``repo``.

    Args:
        repo: Repository root.
        output: Bundle output directory (relative paths resolve under ``repo``).
        state_path: Incremental state file (relative to ``repo``).
        incremental: Only rescan files changed since the last run.
        dry_run: Compute the plan without writing anything.
        excludes: Directories/patterns to skip.
        includes: Paths or globs that override gitignore/excludes.
        use_gitignore: In Git work trees, skip ignored untracked files.
        max_files: Hard cap on emitted files.
        max_bytes: Per-file size cap.
        jobs: Worker threads (0 = CPU count, 1 = sequential).
        api_concepts: Also emit per-symbol ``API`` concepts for large files.
        api_min_lines: Minimum source line count for API concepts.
        api_max_per_file: Cap on per-symbol concepts per source file.

    Returns:
        A :class:`GenerateReport`.
    """
    root = git_root(repo)
    output_dir = output if output.is_absolute() else root / output
    state_file = state_path if state_path.is_absolute() else root / state_path
    report = GenerateReport()

    state = load_state(state_file)
    head = git_head(root)
    changed: list[Path] | None = None
    if incremental and state.get("last_commit"):
        changed = git_changed_files(root, str(state["last_commit"]))
        if changed is None:
            changed = None  # Git missing: fall back to full scan

    sources, skipped = scan_files(
        root,
        paths=changed,
        excludes=excludes,
        includes=includes,
        use_gitignore=use_gitignore,
        max_files=max_files,
        max_bytes=max_bytes,
        jobs=jobs,
    )
    report.skipped.extend(skipped)
    stamp = datetime.now(UTC).replace(microsecond=0).isoformat()

    new_records: dict[str, Any] = (
        dict(state.get("files", {})) if incremental and changed is not None else {}
    )
    previous_files = state.get("files", {})

    def _concept_ref(path: Path) -> str:
        try:
            return path.relative_to(root).as_posix()
        except ValueError:
            return str(path.resolve())

    def _plan(
        source: SourceFile,
    ) -> tuple[SourceFile, Path, dict[str, Any], str, list[tuple[Path, str]]]:
        destination = concept_path_for(output_dir, source)
        record = {
            "source": source.relative.as_posix(),
            "concept": _concept_ref(destination),
            "size": source.size,
            "lines": source.lines,
            "hash": source.content_hash,
        }
        existing = (
            parse_concept(destination, root=output_dir)
            if destination.exists()
            else None
        )
        preserved_id = existing.okf_id if existing is not None else None
        state_prior = (
            previous_files.get(source.relative.as_posix())
            if isinstance(previous_files, dict)
            else None
        )
        file_stamp = stamp
        if (
            existing is not None
            and existing.generated is not None
            and existing.generated.at
        ):
            existing_hash = existing.frontmatter.get("x-okfoo-source-hash")
            state_matches = (
                isinstance(state_prior, dict)
                and state_prior.get("hash") == source.content_hash
            )
            if existing_hash == source.content_hash or state_matches:
                file_stamp = existing.generated.at

        content = render_source_concept(
            source,
            generated_at=file_stamp,
            okf_id=preserved_id,
            source_hash=source.content_hash,
        )

        api_entries: list[tuple[Path, str]] = []
        api_refs: list[str] = []
        if api_concepts and source.lines >= api_min_lines:
            for symbol in extract_api_symbols(
                source.path, max_symbols=api_max_per_file
            ):
                api_path = api_concept_path_for(output_dir, source, symbol)
                existing_api = (
                    parse_concept(api_path, root=output_dir)
                    if api_path.exists()
                    else None
                )
                api_entries.append(
                    (
                        api_path,
                        render_api_concept(
                            source,
                            symbol,
                            generated_at=file_stamp,
                            okf_id=existing_api.okf_id if existing_api else None,
                            source_hash=source.content_hash,
                        ),
                    )
                )
                api_refs.append(_concept_ref(api_path))
        if api_refs:
            record["api"] = api_refs
        return source, destination, record, content, api_entries

    workers = max(1, jobs or (os.cpu_count() or 1))
    if workers == 1:
        plans = [_plan(source) for source in sources]
    else:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            plans = list(pool.map(_plan, sources))

    def _write(destination: Path, content: str) -> None:
        if destination.exists() and destination.read_text(encoding="utf-8") == content:
            report.unchanged.append(destination)
            return
        if dry_run:
            report.written.append(destination)
            return
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(content, encoding="utf-8")
        report.written.append(destination)

    current_api: set[Path] = set()
    for source, destination, record, content, api_entries in plans:
        new_records[source.relative.as_posix()] = record
        _write(destination, content)
        for api_path, api_content in api_entries:
            current_api.add(api_path)
            _write(api_path, api_content)

    # Remove API concepts that were generated for a previous run but are no
    # longer part of the plan: deleted symbols, files that dropped below the
    # threshold, or an invocation with API concepts disabled.
    previous_api: set[Path] = set()
    previous_records = (
        previous_files.values() if isinstance(previous_files, dict) else ()
    )
    for record in previous_records:
        if not isinstance(record, dict):
            continue
        raw_api = record.get("api")
        if not isinstance(raw_api, list):
            continue
        for raw_path in raw_api:
            if not isinstance(raw_path, str):
                continue
            candidate = Path(raw_path)
            previous_api.add(candidate if candidate.is_absolute() else root / candidate)
    for api_file in sorted(previous_api - current_api):
        if not api_file.exists():
            continue
        concept = parse_concept(api_file, root=output_dir)
        if concept is None or concept.generated is None:
            continue
        if not concept.generated.by.startswith("okfoo/"):
            continue
        if not dry_run:
            api_file.unlink()
        report.pruned.append(api_file)

    # Prune generated concepts whose source no longer exists. Checking the
    # filesystem (rather than only the changed-set) also catches deletions,
    # which Git's ACMR diff filter intentionally omits.
    if changed is not None:
        for source_key, record in list(state.get("files", {}).items()):
            if not isinstance(record, dict):
                continue
            source_rel = record.get("source")
            if not isinstance(source_rel, str):
                continue
            if (root / source_rel).exists():
                continue
            concept_rel = record.get("concept")
            if not isinstance(concept_rel, str):
                continue
            concept_path = Path(concept_rel)
            concept_file = (
                concept_path if concept_path.is_absolute() else root / concept_path
            )
            if concept_file.exists():
                if not dry_run:
                    concept_file.unlink()
                report.pruned.append(concept_file)
            new_records.pop(source_key, None)

    if not dry_run:
        state = {
            "version": _STATE_VERSION,
            "last_commit": head,
            "generated_at": stamp,
            "files": new_records,
        }
        save_state(state_file, state)
        report.commit = head
    return report


@beartype
def prune_orphans(
    repo: Path,
    *,
    output: Path = DEFAULT_OUTPUT,
    dry_run: bool = False,
) -> list[Path]:
    """Remove generated concepts whose source file no longer exists.

    Only concepts whose ``generated.by`` starts with ``okfoo/`` are
    candidates; author-owned files are never removed.
    """
    from okfoo.parser import parse_concept

    root = git_root(repo)
    bundle = output if output.is_absolute() else root / output
    removed: list[Path] = []
    if not bundle.exists():
        return removed
    for path in sorted(bundle.rglob("*.md")):
        concept = parse_concept(path, root=bundle)
        if concept is None or concept.generated is None:
            continue
        if not concept.generated.by.startswith("okfoo/"):
            continue
        raw = concept.frontmatter.get("resource")
        if not isinstance(raw, str):
            continue
        # Per-symbol API concepts point at `/path#symbol`; the fragment is not
        # part of the filesystem path.
        source_path = raw.split("#", 1)[0]
        source = root / source_path.lstrip("/")
        if source.exists():
            continue
        if not dry_run:
            path.unlink()
        removed.append(path)
    return removed


# ---------------------------------------------------------------------------
# Git hook
# ---------------------------------------------------------------------------


@beartype
def install_hook(repo: Path, *, hook_type: str = "post-commit") -> Path:
    """Install a Git hook that refreshes the bundle after each commit.

    Args:
        repo: Repository root.
        hook_type: ``post-commit`` or ``pre-commit``.

    Returns:
        The hook path written.

    Raises:
        FileNotFoundError: If ``repo`` is not a Git repository.
    """
    root = git_root(repo)
    git_dir = _git(root, "rev-parse", "--git-dir")
    if git_dir is None:
        raise FileNotFoundError(f"not a git repository: {root}")
    hooks_dir = (root / git_dir / "hooks").resolve()
    hooks_dir.mkdir(parents=True, exist_ok=True)
    hook = hooks_dir / hook_type
    if hook_type == "pre-commit":
        body = (
            "[ -f okf-base.yaml ] || exit 0\n"
            "exec okfoo validate --manifest okf-base.yaml\n"
        )
    else:
        body = "okfoo sync --quiet || true\n"
    script = (
        "#!/bin/sh\n"
        "# Installed by okfoo: keep the knowledge bundle in sync and conformant.\n"
        "command -v okfoo >/dev/null 2>&1 || exit 0\n"
        f"{body}"
    )
    hook.write_text(script, encoding="utf-8")
    hook.chmod(0o755)
    return hook


@beartype
def uninstall_hook(repo: Path, *, hook_type: str = "post-commit") -> bool:
    """Remove a hook previously installed by :func:`install_hook`."""
    root = git_root(repo)
    git_dir = _git(root, "rev-parse", "--git-dir")
    if git_dir is None:
        return False
    hook = (root / git_dir / "hooks" / hook_type).resolve()
    if hook.exists() and "Installed by okfoo" in hook.read_text(encoding="utf-8"):
        hook.unlink()
        return True
    return False


__all__ = [
    "API_CONCEPT_TYPE",
    "DEFAULT_API_MAX_PER_FILE",
    "DEFAULT_API_MIN_LINES",
    "DEFAULT_OUTPUT",
    "DEFAULT_STATE",
    "ApiSymbol",
    "DocComment",
    "GenerateReport",
    "SourceFile",
    "api_concept_path_for",
    "classify",
    "concept_path_for",
    "extract_api_symbols",
    "extract_documentation",
    "extract_symbols",
    "generate",
    "git_changed_files",
    "git_head",
    "git_root",
    "install_hook",
    "load_state",
    "prune_orphans",
    "render_api_concept",
    "render_source_concept",
    "save_state",
    "scan_files",
    "uninstall_hook",
]
