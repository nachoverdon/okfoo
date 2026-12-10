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
  at: '2026-12-10T10:32:15+00:00'
sources:
- id: source
  resource: /src/okfoo/importer.py
  title: src/okfoo/importer.py
  last_modified: '2026-12-10T10:32:15+00:00'
x-okfoo-source-hash: 4230baddf1f906ed39faf8b89a919e58afcdb3900ed4d9cac6eebd34975249f3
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
| Bytes | 18927 |
| Lines | 591 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `ImportError_` | 54 |
| class | `ImportResult` | 59 |
| class | `_HTMLTextExtractor` | 73 |
| method | `_HTMLTextExtractor.__init__` | 78 |
| method | `_HTMLTextExtractor.handle_starttag` | 83 |
| method | `_HTMLTextExtractor.handle_endtag` | 89 |
| method | `_HTMLTextExtractor.handle_data` | 95 |
| method | `_HTMLTextExtractor.text` | 99 |
| function | `_convert_markdown` | 105 |
| function | `_convert_text` | 118 |
| function | `_convert_csv` | 124 |
| function | `_escape_cell` | 143 |
| function | `_convert_html` | 148 |
| function | `_convert_pdf` | 169 |
| function | `_convert_docx` | 185 |
| function | `_convert_xlsx` | 199 |
| function | `_convert_pptx` | 224 |
| function | `_convert_ipynb` | 242 |
| function | `_convert_ebook` | 290 |
| function | `convert` | 343 |
| function | `_first_heading` | 369 |
| function | `chunk_markdown` | 378 |
| function | `_target_for` | 427 |
| function | `_render_document` | 438 |
| function | `import_document` | 467 |
| function | `import_documents` | 554 |

## API Documentation

````text
[module] importer

Import real documents into an OKF bundle.

Ported from ``superops-team/okf``'s ``okf add`` pipeline. Conversion is
best-effort and dependency-optional: PDF, DOCX, XLSX, PPTX and HTML support is
enabled when the corresponding library is installed, while Markdown, text and
CSV work with the standard library alone.

Long documents are additionally split into heading-aware ``__cN`` concepts so
semantic search can retrieve inside a large file, mirroring okf's lifecycle.

[class] ImportError_

Raised when a document cannot be converted.

[class] ImportResult

Outcome of importing one document.

[class] _HTMLTextExtractor

Minimal HTML-to-text fallback when ``markdownify`` is unavailable.

[function] _convert_ipynb

Convert a Jupyter notebook to Markdown (markdown + code cells).

[function] _convert_ebook

Convert MOBI/AZW via an external Calibre ``ebook-convert``.

Calibre is an optional external tool (GPL-3.0), invoked as a subprocess and
never bundled or linked. A clear error is raised when it is not installed.

[function] convert

Convert a document to Markdown.

Args:
    path: Document to convert.

Returns:
    ``(markdown, title, warnings)``.

Raises:
    ImportError_: If the format is unsupported or an optional dependency
        is missing.

[function] chunk_markdown

Split Markdown on ATX headings into bounded chunks.

Code fences and tables are kept intact: a chunk boundary is only inserted
before a heading, never inside a fenced block or a table.

Args:
    content: Markdown body.
    max_chars: Soft maximum size of a chunk.

Returns:
    Non-empty chunks, each starting with its own heading when available.

[function] import_document

Import one document, optionally emitting derived chunk concepts.

Args:
    source: Document to import.
    output: Bundle output directory.
    repo_root: Repository root used for bundle-relative paths.
    chunk_words: Word count above which derived ``__cN`` concepts are
        written.
    dry_run: Compute the plan without writing.

Returns:
    An :class:`ImportResult`.

Raises:
    ImportError_: If conversion fails or a dependency is missing.

[function] import_documents

Import several documents, continuing past per-file failures.

Returns:
    One result per successful import; failures are reported via
    :class:`ImportError_` propagation when ``len(sources) == 1``.
````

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
import json
import re
import shutil
import subprocess
import tempfile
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
        ".mobi",
        ".azw",
        ".azw3",
        ".epub",
        ".ipynb",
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
    header = rows[0]
    lines = [
        "| " + " | ".join(_escape_cell(cell) for cell in header) + " |",
        "| " + " | ".join("---" for _ in header) + " |",
    ]
    for row in rows[1:]:
        padded = list(row) + [""] * (len(header) - len(row))
        lines.append("| " + " | ".join(_escape_cell(cell) for cell in padded) + " |")
    body = f"# {path.stem}\n\n" + "\n".join(lines)
    return body, path.stem, []


@beartype
def _escape_cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ")


@beartype
def _convert_html(path: Path) -> tuple[str, str, list[str]]:
    raw = path.read_text(encoding="utf-8", errors="replace")
    title = path.stem
    match = re.search(r"<title[^>]*>(.*?)</title>", raw, re.IGNORECASE | re.DOTALL)
    if match:
        title = re.sub(r"\s+", " ", match.group(1)).strip() or title
    try:
        from markdownify import markdownify as _markdownify  # type: ignore[import-not-found]
    except ImportError:
        parser = _HTMLTextExtractor()
        parser.feed(raw)
        return (
            parser.text(),
            title,
            ["markdownify not installed: used plain-text fallback"],
        )
    text = _markdownify(raw, heading_style="ATX", strip=["script", "style"])
    return text.strip(), title, []


@beartype
def _convert_pdf(path: Path) -> tuple[str, str, list[str]]:
    try:
        from pypdf import PdfReader  # type: ignore[import-not-found]
    except ImportError as exc:
        raise ImportError_(
            "PDF import needs the 'pypdf' extra: pip install 'okfoo[docs]'"
        ) from exc
    reader = PdfReader(str(path))
    pages = [page.extract_text() or "" for page in reader.pages]
    text = "\n\n".join(page.strip() for page in pages if page.strip())
    if not text:
        raise ImportError_(f"{path}: no extractable text (scanned PDF?)")
    return text, path.stem, []


@beartype
def _convert_docx(path: Path) -> tuple[str, str, list[str]]:
    try:
        import docx  # type: ignore[import-not-found]
    except ImportError as exc:
        raise ImportError_(
            "DOCX import needs the 'python-docx' extra: pip install 'okfoo[docs]'"
        ) from exc
    document = docx.Document(str(path))
    paragraphs = [p.text.strip() for p in document.paragraphs if p.text.strip()]
    body = "\n\n".join(paragraphs)
    return body, path.stem, []


@beartype
def _convert_xlsx(path: Path) -> tuple[str, str, list[str]]:
    try:
        import openpyxl  # type: ignore[import-not-found]
    except ImportError as exc:
        raise ImportError_(
            "XLSX import needs the 'openpyxl' extra: pip install 'okfoo[docs]'"
        ) from exc
    workbook = openpyxl.load_workbook(str(path), read_only=True, data_only=True)
    parts: list[str] = []
    for sheet in workbook.worksheets:
        rows = list(sheet.iter_rows(values_only=True))
        if not rows:
            continue
        parts.append(f"# {sheet.title}\n")
        header = ["" if cell is None else str(cell) for cell in rows[0]]
        parts.append("| " + " | ".join(header) + " |")
        parts.append("| " + " | ".join("---" for _ in header) + " |")
        for row in rows[1:]:
            cells = ["" if cell is None else str(cell) for cell in row]
            parts.append("| " + " | ".join(_escape_cell(c) for c in cells) + " |")
        parts.append("")
    return "\n".join(parts), path.stem, []


@beartype
def _convert_pptx(path: Path) -> tuple[str, str, list[str]]:
    try:
        from pptx import Presentation  # type: ignore[import-not-found]
    except ImportError as exc:
        raise ImportError_(
            "PPTX import needs the 'python-pptx' extra: pip install 'okfoo[docs]'"
        ) from exc
    presentation = Presentation(str(path))
    parts: list[str] = []
    for index, slide in enumerate(presentation.slides, start=1):
        parts.append(f"# Slide {index}")
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text.strip():
                parts.append(shape.text.strip())
    return "\n\n".join(parts), path.stem, []


@beartype
def _convert_ipynb(path: Path) -> tuple[str, str, list[str]]:
    """Convert a Jupyter notebook to Markdown (markdown + code cells)."""
    try:
        payload = json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except (OSError, ValueError) as exc:
        raise ImportError_(f"{path}: invalid notebook: {exc}") from exc
    cells = payload.get("cells") if isinstance(payload, dict) else None
    if not isinstance(cells, list):
        raise ImportError_(f"{path}: notebook has no cells")

    language = "python"
    metadata = payload.get("metadata")
    if isinstance(metadata, dict):
        language_info = metadata.get("language_info")
        if isinstance(language_info, dict):
            name = language_info.get("name")
            if isinstance(name, str) and name.strip():
                language = name.strip()

    parts: list[str] = []
    title: str | None = None
    for cell in cells:
        if not isinstance(cell, dict):
            continue
        source = cell.get("source")
        if isinstance(source, list):
            text = "".join(str(part) for part in source)
        elif isinstance(source, str):
            text = source
        else:
            continue
        if not text.strip():
            continue
        cell_type = cell.get("cell_type")
        if cell_type == "markdown":
            parts.append(text.strip())
            if title is None:
                title = _first_heading(text)
        elif cell_type == "code":
            parts.append(f"```{language}\n{text.rstrip()}\n```")

    body = "\n\n".join(parts).strip()
    if not body:
        raise ImportError_(f"{path}: notebook has no text cells")
    return body, title or path.stem, []


@beartype
def _convert_ebook(path: Path) -> tuple[str, str, list[str]]:
    """Convert MOBI/AZW via an external Calibre ``ebook-convert``.

    Calibre is an optional external tool (GPL-3.0), invoked as a subprocess and
    never bundled or linked. A clear error is raised when it is not installed.
    """
    tool = shutil.which("ebook-convert")
    if tool is None:
        raise ImportError_(
            "MOBI/AZW import needs Calibre's 'ebook-convert' on PATH; "
            "install Calibre or convert the file to EPUB/PDF first"
        )
    try:
        with tempfile.TemporaryDirectory(prefix="okfoo-ebook-") as tmp:
            output = Path(tmp) / "converted.txt"
            result = subprocess.run(
                [tool, str(path), str(output), "--quiet"],
                capture_output=True,
                text=True,
                timeout=120,
                check=False,
            )
            if result.returncode != 0 or not output.exists():
                detail = (result.stderr or result.stdout or "").strip().splitlines()
                message = detail[-1] if detail else f"exit {result.returncode}"
                raise ImportError_(f"{path}: ebook-convert failed: {message}")
            text = output.read_text(encoding="utf-8", errors="replace").strip()
    except subprocess.TimeoutExpired as exc:
        raise ImportError_(f"{path}: ebook-convert timed out") from exc
    if not text:
        raise ImportError_(f"{path}: ebook-convert produced no text")
    return text, path.stem, []


_CONVERTERS = {
    ".md": _convert_markdown,
    ".markdown": _convert_markdown,
    ".txt": _convert_text,
    ".csv": _convert_csv,
    ".html": _convert_html,
    ".htm": _convert_html,
    ".pdf": _convert_pdf,
    ".docx": _convert_docx,
    ".xlsx": _convert_xlsx,
    ".pptx": _convert_pptx,
    ".mobi": _convert_ebook,
    ".azw": _convert_ebook,
    ".azw3": _convert_ebook,
    ".ipynb": _convert_ipynb,
}


@beartype
def convert(path: Path) -> tuple[str, str, list[str]]:
    """Convert a document to Markdown.

    Args:
        path: Document to convert.

    Returns:
        ``(markdown, title, warnings)``.

    Raises:
        ImportError_: If the format is unsupported or an optional dependency
            is missing.
    """
    converter = _CONVERTERS.get(path.suffix.lower())
    if converter is None:
        supported = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        raise ImportError_(f"{path}: unsupported format (supported: {supported})")
    return converter(path)


# ---------------------------------------------------------------------------
# Chunking
# ---------------------------------------------------------------------------


@beartype
def _first_heading(content: str) -> str | None:
    for line in content.splitlines():
        match = re.match(r"^#{1,6}\s+(.*\S)\s*$", line)
        if match:
            return match.group(1)
    return None


@beartype
def chunk_markdown(content: str, *, max_chars: int = MAX_CHUNK_CHARS) -> list[str]:
    """Split Markdown on ATX headings into bounded chunks.

    Code fences and tables are kept intact: a chunk boundary is only inserted
    before a heading, never inside a fenced block or a table.

    Args:
        content: Markdown body.
        max_chars: Soft maximum size of a chunk.

    Returns:
        Non-empty chunks, each starting with its own heading when available.
    """
    lines = content.splitlines()
    chunks: list[str] = []
    current: list[str] = []
    current_len = 0
    in_fence = False

    def flush() -> None:
        nonlocal current, current_len
        text = "\n".join(current).strip()
        if text:
            chunks.append(text)
        current = []
        current_len = 0

    for line in lines:
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
        is_heading = not in_fence and re.match(r"^#{1,6}\s+", line) is not None
        is_table_row = not in_fence and line.lstrip().startswith("|")
        if is_heading and current and current_len + len(line) > max_chars:
            flush()
        current.append(line)
        current_len += len(line) + 1
        if current_len > max_chars and not in_fence and not is_table_row:
            flush()
    flush()
    return chunks


# ---------------------------------------------------------------------------
# Import
# ---------------------------------------------------------------------------


@beartype
def _target_for(output: Path, source: Path, repo_root: Path | None) -> Path:
    if repo_root is not None:
        try:
            relative = source.resolve().relative_to(repo_root.resolve())
            return output / f"{relative.as_posix()}.md"
        except ValueError:
            pass
    return output / f"{source.stem}.md"


@beartype
def _render_document(
    *,
    markdown: str,
    title: str,
    source: Path,
    resource: str,
    stamp: str,
) -> str:
    concept = new_concept(
        concept_type="Document",
        title=title,
        description=f"Imported document {source.name}.",
        resource=resource,
        tags=("imported", source.suffix.lstrip(".").lower()),
        body=markdown,
    )
    concept.frontmatter["generated"] = {"by": IMPORTER_ACTOR, "at": stamp}
    concept.frontmatter["sources"] = [
        {
            "id": "document",
            "resource": resource,
            "title": source.name,
            "last_modified": stamp,
        }
    ]
    return serialize_concept(concept)


@beartype
def import_document(
    source: Path,
    *,
    output: Path,
    repo_root: Path | None = None,
    chunk_words: int = DEFAULT_CHUNK_WORDS,
    dry_run: bool = False,
) -> ImportResult:
    """Import one document, optionally emitting derived chunk concepts.

    Args:
        source: Document to import.
        output: Bundle output directory.
        repo_root: Repository root used for bundle-relative paths.
        chunk_words: Word count above which derived ``__cN`` concepts are
            written.
        dry_run: Compute the plan without writing.

    Returns:
        An :class:`ImportResult`.

    Raises:
        ImportError_: If conversion fails or a dependency is missing.
    """
    if not source.is_file():
        raise ImportError_(f"{source}: not a file")
    markdown, title, warnings = convert(source)
    if not markdown.strip():
        raise ImportError_(f"{source}: conversion produced no text")
    stamp = datetime.now(UTC).replace(microsecond=0).isoformat()

    destination = _target_for(output, source, repo_root)
    try:
        resource = (
```
