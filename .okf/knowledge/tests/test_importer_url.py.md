---
type: Source
title: test_importer_url.py
description: Source file tests/test_importer_url.py (python).
resource: /tests/test_importer_url.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T10:37:07+00:00'
sources:
- id: source
  resource: /tests/test_importer_url.py
  title: tests/test_importer_url.py
  last_modified: '2026-12-10T10:37:07+00:00'
x-okfoo-source-hash: 3b3b46042f08ae3af1f3649765f45de84e7ade69b1fa2e8555ab9e2918c12738
---

# Overview

Auto-generated concept for `tests/test_importer_url.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_importer_url.py` |
| Bytes | 2183 |
| Lines | 67 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `_Handler` | 15 |
| method | `_Handler.do_GET` | 16 |
| method | `_Handler.log_message` | 27 |
| function | `url_server` | 32 |
| function | `test_validate_url_rejects_private_and_bad_schemes` | 43 |
| function | `test_import_url_blocks_private_by_default` | 52 |
| function | `test_import_url_with_allow_private` | 57 |

## API Documentation

````text
[module] test_importer_url

Tests for URL import and SSRF validation.
````

## Content

Excerpt of `tests/test_importer_url.py` (captured at generation).

```python
"""Tests for URL import and SSRF validation."""

from __future__ import annotations

import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from okfoo.importer import ImportError_, import_url, validate_url
from okfoo.parser import parse_concept


class _Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802
        body = (
            b"<html><head><title>Remote</title></head>"
            b"<body><h1>Remote doc</h1><p>Downloaded.</p></body></html>"
        )
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        return


@pytest.fixture()
def url_server():
    server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}/page.html"
    finally:
        server.shutdown()
        server.server_close()


def test_validate_url_rejects_private_and_bad_schemes() -> None:
    with pytest.raises(ImportError_):
        validate_url("http://127.0.0.1/x")
    with pytest.raises(ImportError_):
        validate_url("file:///etc/passwd")
    with pytest.raises(ImportError_):
        validate_url("http://user:pass@example.com/x")


def test_import_url_blocks_private_by_default(url_server: str, tmp_path: Path) -> None:
    with pytest.raises(ImportError_):
        import_url(url_server, output=tmp_path / "bundle")


def test_import_url_with_allow_private(url_server: str, tmp_path: Path) -> None:
    output = tmp_path / "bundle"
    result = import_url(
        url_server, output=output, repo_root=tmp_path, allow_private=True
    )
    assert result.concepts
    concept = parse_concept(result.concepts[0], root=output)
    assert concept is not None
    assert concept.type == "Document"
    assert "Remote doc" in concept.body
    assert concept.frontmatter["sources"][0]["resource"] == url_server
```
