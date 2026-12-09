"""Tests for document import and chunking."""

from __future__ import annotations

from pathlib import Path

from okfoo.importer import chunk_markdown, convert, import_document
from okfoo.parser import parse_concept


def test_convert_csv(tmp_path: Path) -> None:
    path = tmp_path / "data.csv"
    path.write_text("name,age\nalice,30\nbob,40\n", encoding="utf-8")
    markdown, title, _ = convert(path)
    assert "| name | age |" in markdown
    assert "| alice | 30 |" in markdown
    assert title == "data"


def test_convert_markdown_strips_frontmatter(tmp_path: Path) -> None:
    path = tmp_path / "doc.md"
    path.write_text("---\ntitle: X\n---\n\n# Real\n\nBody.\n", encoding="utf-8")
    markdown, title, _ = convert(path)
    assert markdown.startswith("# Real")
    assert title == "Real"


def test_chunk_markdown_keeps_fences() -> None:
    content = "# A\n\ntext\n\n```python\nx = 1\n```\n\n## B\n\nmore\n"
    chunks = chunk_markdown(content, max_chars=20)
    fenced = [c for c in chunks if "```python" in c]
    assert fenced, "the fenced block should survive chunking"
    # A fenced block is never split: opening and closing fences stay together.
    assert fenced[0].count("```") == 2


def test_import_creates_concept_and_chunks(tmp_path: Path) -> None:
    source = tmp_path / "report.md"
    body = "\n\n".join(f"## Section {i}\n\n" + ("word " * 400) for i in range(6))
    source.write_text(body, encoding="utf-8")
    output = tmp_path / "bundle"
    result = import_document(source, output=output, repo_root=tmp_path)
    assert result.concepts
    concept = parse_concept(result.concepts[0], root=output)
    assert concept is not None
    assert concept.type == "Document"
    # > 2000 words => derived chunk concepts.
    assert len(result.concepts) > 1
    chunks = [parse_concept(p, root=output) for p in result.concepts[1:]]
    assert all(c is not None and c.type == "Document Chunk" for c in chunks)


def test_imported_concepts_are_pruned_with_source(tmp_path: Path) -> None:
    from okfoo.generate import prune_orphans

    source = tmp_path / "report.md"
    body = "\n\n".join(f"## Section {i}\n\n" + ("word " * 400) for i in range(6))
    source.write_text(body, encoding="utf-8")
    output = tmp_path / "bundle"
    import_document(source, output=output, repo_root=tmp_path)
    source.unlink()

    removed = prune_orphans(tmp_path, output=Path("bundle"))
    assert any(path.name == "report.md.md" for path in removed)
    assert any("__c1" in path.name for path in removed)
    assert not list(output.glob("report.md*"))
