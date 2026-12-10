---
type: Source
title: test_importer_converters.py
description: Source file tests/test_importer_converters.py (python).
resource: /tests/test_importer_converters.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T10:33:27+00:00'
sources:
- id: source
  resource: /tests/test_importer_converters.py
  title: tests/test_importer_converters.py
  last_modified: '2026-12-10T10:33:27+00:00'
x-okfoo-source-hash: 68ee511f36b8f3eb4dbe72a05647df9b8dbda0180ac7273d72a16404687dfb43
okf_id: okf_209ee3930c7ab0fd1800e71e567e6a40
---

# Overview

Auto-generated concept for `tests/test_importer_converters.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_importer_converters.py` |
| Bytes | 7895 |
| Lines | 256 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_fake` | 16 |
| function | `test_convert_pdf` | 24 |
| function | `test_convert_pdf_without_text` | 44 |
| function | `test_convert_docx` | 56 |
| function | `test_convert_xlsx` | 72 |
| function | `test_convert_pptx` | 91 |
| function | `test_convert_mobi_without_calibre` | 108 |
| function | `test_convert_mobi_with_calibre` | 116 |
| function | `test_convert_ebook_failure` | 133 |
| function | `test_convert_ipynb` | 148 |
| function | `test_convert_ipynb_invalid` | 171 |
| function | `test_convert_epub` | 178 |
| function | `test_convert_epub_missing_container` | 211 |
| function | `test_convert_html_fallback` | 219 |
| function | `test_missing_optional_dependency` | 232 |
| function | `test_unsupported_format` | 240 |
| function | `test_import_documents_partial_failure` | 247 |

## API Documentation

````text
[module] test_importer_converters

Tests for optional document converters using fake third-party modules.
````

## Content

Excerpt of `tests/test_importer_converters.py` (captured at generation).

```python
"""Tests for optional document converters using fake third-party modules."""

from __future__ import annotations

import json
import sys
import types
import zipfile
from pathlib import Path

import pytest

from okfoo.importer import ImportError_, convert, import_documents


def _fake(monkeypatch, name: str, **attrs) -> types.ModuleType:
    module = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(module, key, value)
    monkeypatch.setitem(sys.modules, name, module)
    return module


def test_convert_pdf(tmp_path: Path, monkeypatch) -> None:
    class Page:
        def __init__(self, text: str) -> None:
            self._text = text

        def extract_text(self) -> str:
            return self._text

    class Reader:
        def __init__(self, _path: str) -> None:
            self.pages = [Page("Hello"), Page("World")]

    _fake(monkeypatch, "pypdf", PdfReader=Reader)
    path = tmp_path / "doc.pdf"
    path.write_bytes(b"%PDF")
    markdown, title, _ = convert(path)
    assert "Hello" in markdown and "World" in markdown
    assert title == "doc"


def test_convert_pdf_without_text(tmp_path: Path, monkeypatch) -> None:
    class Reader:
        def __init__(self, _path: str) -> None:
            self.pages = []

    _fake(monkeypatch, "pypdf", PdfReader=Reader)
    path = tmp_path / "empty.pdf"
    path.write_bytes(b"%PDF")
    with pytest.raises(ImportError_):
        convert(path)


def test_convert_docx(tmp_path: Path, monkeypatch) -> None:
    class Paragraph:
        def __init__(self, text: str) -> None:
            self.text = text

    class Document:
        def __init__(self, _path: str) -> None:
            self.paragraphs = [Paragraph("First"), Paragraph(""), Paragraph("Second")]

    _fake(monkeypatch, "docx", Document=Document)
    path = tmp_path / "doc.docx"
    path.write_bytes(b"PK")
    markdown, _, _ = convert(path)
    assert "First" in markdown and "Second" in markdown


def test_convert_xlsx(tmp_path: Path, monkeypatch) -> None:
    class Sheet:
        title = "Sheet1"

        def iter_rows(self, values_only: bool = True):
            assert values_only is True
            return iter([("name", "age"), ("alice", 30)])

    class Workbook:
        worksheets = [Sheet()]

    _fake(monkeypatch, "openpyxl", load_workbook=lambda *a, **k: Workbook())
    path = tmp_path / "data.xlsx"
    path.write_bytes(b"PK")
    markdown, _, _ = convert(path)
    assert "| name | age |" in markdown
    assert "| alice | 30 |" in markdown


def test_convert_pptx(tmp_path: Path, monkeypatch) -> None:
    class Shape:
        text = "Slide text"

    class Slide:
        shapes = [Shape()]

    class Presentation:
        slides = [Slide()]

    _fake(monkeypatch, "pptx", Presentation=lambda *a, **k: Presentation())
    path = tmp_path / "deck.pptx"
    path.write_bytes(b"PK")
    markdown, _, _ = convert(path)
    assert "Slide text" in markdown


def test_convert_mobi_without_calibre(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr("okfoo.importer.shutil.which", lambda _name: None)
    path = tmp_path / "book.mobi"
    path.write_bytes(b"mobi")
    with pytest.raises(ImportError_):
        convert(path)


def test_convert_mobi_with_calibre(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(
        "okfoo.importer.shutil.which", lambda _name: "/usr/bin/ebook-convert"
    )

    def fake_run(args, **_kwargs):
        Path(args[2]).write_text("MOBI text", encoding="utf-8")
        return types.SimpleNamespace(returncode=0, stdout="", stderr="")

    monkeypatch.setattr("okfoo.importer.subprocess.run", fake_run)
    path = tmp_path / "book.mobi"
    path.write_bytes(b"mobi")
    markdown, title, _ = convert(path)
    assert markdown == "MOBI text"
    assert title == "book"


def test_convert_ebook_failure(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(
        "okfoo.importer.shutil.which", lambda _name: "/usr/bin/ebook-convert"
    )

    def fake_run(_args, **_kwargs):
        return types.SimpleNamespace(returncode=1, stdout="", stderr="boom")

    monkeypatch.setattr("okfoo.importer.subprocess.run", fake_run)
    path = tmp_path / "book.azw3"
    path.write_bytes(b"azw3")
    with pytest.raises(ImportError_):
        convert(path)


def test_convert_ipynb(tmp_path: Path) -> None:
    notebook = {
        "metadata": {"language_info": {"name": "python"}},
        "cells": [
            {
                "cell_type": "markdown",
                "source": ["# Notebook title\n", "\n", "Intro text."],
            },
            {
                "cell_type": "code",
                "source": ["print('hello')\n"],
            },
        ],
    }
    path = tmp_path / "demo.ipynb"
    path.write_text(json.dumps(notebook), encoding="utf-8")
    markdown, title, _ = convert(path)
    assert title == "Notebook title"
    assert "Intro text." in markdown
    assert "```python" in markdown
    assert "print('hello')" in markdown


def test_convert_ipynb_invalid(tmp_path: Path) -> None:
    path = tmp_path / "bad.ipynb"
    path.write_text("not json", encoding="utf-8")
    with pytest.raises(ImportError_):
        convert(path)


def test_convert_epub(tmp_path: Path) -> None:
    container = """\
<?xml version="1.0"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>
"""
    opf = """\
<?xml version="1.0"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:title>Example book</dc:title>
  </metadata>
  <manifest>
    <item id="c1" href="chapter1.xhtml" media-type="application/xhtml+xml"/>
  </manifest>
  <spine><itemref idref="c1"/></spine>
</package>
"""
    chapter = "<html><body><h1>Chapter</h1><p>Hello EPUB.</p></body></html>"
    path = tmp_path / "book.epub"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("META-INF/container.xml", container)
        archive.writestr("OEBPS/content.opf", opf)
        archive.writestr("OEBPS/chapter1.xhtml", chapter)
    markdown, title, _ = convert(path)
    assert title == "Example book"
    assert "Chapter" in markdown
    assert "Hello EPUB." in markdown


def test_convert_epub_missing_container(tmp_path: Path) -> None:
    path = tmp_path / "bad.epub"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("other.txt", "x")
    with pytest.raises(ImportError_):
        convert(path)


def test_convert_html_fallback(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setitem(sys.modules, "markdownify", None)
    path = tmp_path / "page.html"
    path.write_text(
        "<html><head><title>Page</title></head><body><h1>Hi</h1><p>Body</p></body></html>",
        encoding="utf-8",
    )
    markdown, title, warnings = convert(path)
    assert title == "Page"
    assert "Hi" in markdown and "Body" in markdown
    assert warnings


def test_missing_optional_dependency(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setitem(sys.modules, "pypdf", None)
    path = tmp_path / "doc.pdf"
    path.write_bytes(b"%PDF")
    with pytest.raises(ImportError_):
        convert(path)


def test_unsupported_format(tmp_path: Path) -> None:
    path = tmp_path / "file.xyz"
    path.write_text("data", encoding="utf-8")
    with pytest.raises(ImportError_):
        convert(path)


def test_import_documents_partial_failure(tmp_path: Path) -> None:
    good = tmp_path / "good.md"
    good.write_text("# Good\n\nText.\n", encoding="utf-8")
    bad = tmp_path / "bad.xyz"
    bad.write_text("nope", encoding="utf-8")
    results = import_documents(
        [good, bad], output=tmp_path / "bundle", repo_root=tmp_path
    )
    assert len(results) == 1
    assert results[0].source == good
```
