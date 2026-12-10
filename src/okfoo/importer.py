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
import posixpath
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass
from datetime import UTC, datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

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
def _html_string_to_markdown(raw: str) -> str:
    try:
        from markdownify import markdownify as _markdownify  # type: ignore[import-not-found]
    except ImportError:
        parser = _HTMLTextExtractor()
        parser.feed(raw)
        return parser.text()
    return _markdownify(raw, heading_style="ATX", strip=["script", "style"]).strip()


@beartype
def _convert_epub(path: Path) -> tuple[str, str, list[str]]:
    """Extract spine XHTML from an EPUB archive (standard library only)."""
    try:
        archive = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile) as exc:
        raise ImportError_(f"{path}: invalid EPUB: {exc}") from exc

    with archive:
        try:
            container = archive.read("META-INF/container.xml")
        except KeyError as exc:
            raise ImportError_(f"{path}: missing META-INF/container.xml") from exc
        try:
            container_root = ET.fromstring(container)
        except ET.ParseError as exc:
            raise ImportError_(f"{path}: invalid container.xml: {exc}") from exc

        opf_path = next(
            (
                element.get("full-path")
                for element in container_root.iter()
                if element.tag.endswith("rootfile")
            ),
            None,
        )
        if not opf_path:
            raise ImportError_(f"{path}: container.xml has no rootfile")

        try:
            opf = ET.fromstring(archive.read(opf_path))
        except KeyError as exc:
            raise ImportError_(f"{path}: missing OPF package {opf_path}") from exc
        except ET.ParseError as exc:
            raise ImportError_(f"{path}: invalid OPF package: {exc}") from exc

        title: str | None = None
        for element in opf.iter():
            if element.tag.endswith("title") and element.text and title is None:
                title = element.text.strip()

        manifest: dict[str, tuple[str, str]] = {}
        for element in opf.iter():
            if not element.tag.endswith("item"):
                continue
            item_id = element.get("id")
            href = element.get("href")
            media_type = element.get("media-type", "")
            if item_id and href:
                manifest[item_id] = (href, media_type)

        spine_ids = [
            element.get("idref")
            for element in opf.iter()
            if element.tag.endswith("itemref")
        ]
        base = posixpath.dirname(opf_path)
        parts: list[str] = []
        total = 0
        for idref in spine_ids:
            if not idref or idref not in manifest:
                continue
            href, media_type = manifest[idref]
            if media_type not in {"application/xhtml+xml", "text/html"}:
                continue
            epub_path = posixpath.normpath(
                posixpath.join(base, unquote(href)) if base else unquote(href)
            )
            try:
                raw = archive.read(epub_path).decode("utf-8", errors="replace")
            except KeyError:
                continue
            text = _html_string_to_markdown(raw)
            if text:
                parts.append(text)
                total += len(text)
            if len(parts) >= 500 or total >= 5_000_000:
                break

    body = "\n\n".join(parts).strip()
    if not body:
        raise ImportError_(f"{path}: EPUB has no readable text")
    return body, title or path.stem, []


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
    ".epub": _convert_epub,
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
            f"/{source.resolve().relative_to(repo_root.resolve()).as_posix()}"
            if repo_root is not None
            else str(source)
        )
    except ValueError:
        resource = str(source)
    written: list[Path] = [destination]

    if not dry_run:
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(
            _render_document(
                markdown=markdown,
                title=title,
                source=source,
                resource=resource,
                stamp=stamp,
            ),
            encoding="utf-8",
        )

    word_count = len(markdown.split())
    if word_count > chunk_words:
        chunks = chunk_markdown(markdown)
        for index, chunk in enumerate(chunks, start=1):
            chunk_path = destination.with_name(f"{destination.stem}__c{index}.md")
            written.append(chunk_path)
            if dry_run:
                continue
            chunk_concept = new_concept(
                concept_type="Document Chunk",
                title=f"{title} — chunk {index}",
                description=f"Derived chunk {index}/{len(chunks)} of {source.name}.",
                resource=resource,
                tags=("imported", "chunk"),
                body=chunk,
            )
            chunk_concept.frontmatter["generated"] = {
                "by": IMPORTER_ACTOR,
                "at": stamp,
            }
            chunk_concept.frontmatter["derived"] = True
            chunk_concept.frontmatter["derived_from"] = destination.relative_to(
                output
            ).as_posix()
            chunk_path.write_text(serialize_concept(chunk_concept), encoding="utf-8")

    return ImportResult(
        source=source, concepts=tuple(written), title=title, warnings=tuple(warnings)
    )


@beartype
def import_documents(
    sources: list[Path],
    *,
    output: Path,
    repo_root: Path | None = None,
    dry_run: bool = False,
) -> list[ImportResult]:
    """Import several documents, continuing past per-file failures.

    Returns:
        One result per successful import; failures are reported via
        :class:`ImportError_` propagation when ``len(sources) == 1``.
    """
    results: list[ImportResult] = []
    errors: list[str] = []
    for source in sources:
        try:
            results.append(
                import_document(
                    source, output=output, repo_root=repo_root, dry_run=dry_run
                )
            )
        except ImportError_ as exc:
            errors.append(str(exc))
    if errors and not results:
        raise ImportError_("; ".join(errors))
    return results


__all__ = [
    "ImportError_",
    "ImportResult",
    "SUPPORTED_EXTENSIONS",
    "chunk_markdown",
    "convert",
    "import_document",
    "import_documents",
]
