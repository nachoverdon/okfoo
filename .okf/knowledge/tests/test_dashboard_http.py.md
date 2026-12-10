---
type: Source
title: test_dashboard_http.py
description: Source file tests/test_dashboard_http.py (python).
resource: /tests/test_dashboard_http.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T11:52:38+00:00'
sources:
- id: source
  resource: /tests/test_dashboard_http.py
  title: tests/test_dashboard_http.py
  last_modified: '2026-12-10T11:52:38+00:00'
x-okfoo-source-hash: 938133d500cd1697bdd082aa875c655674b926ed4de4ffd69aa451f8fffffdc8
okf_id: okf_d171df5d98b5e1705161dcad755f562f
---

# Overview

Auto-generated concept for `tests/test_dashboard_http.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_dashboard_http.py` |
| Bytes | 2252 |
| Lines | 69 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_get` | 14 |
| function | `test_dashboard_endpoints` | 27 |

## API Documentation

````text
[module] test_dashboard_http

HTTP-level tests for the read-only dashboard.
````

## Content

Excerpt of `tests/test_dashboard_http.py` (captured at generation).

```python
"""HTTP-level tests for the read-only dashboard."""

from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from pathlib import Path

from okfoo.dashboard import make_server


def _get(port: int, path: str) -> tuple[int, str, str]:
    request = urllib.request.Request(f"http://127.0.0.1:{port}{path}")
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            return (
                response.status,
                response.headers.get("Content-Type", ""),
                response.read().decode(),
            )
    except urllib.error.HTTPError as exc:
        return exc.code, exc.headers.get("Content-Type", ""), exc.read().decode()


def test_dashboard_endpoints(bundle: Path) -> None:
    server = make_server(bundle, port=0)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        status, content_type, body = _get(port, "/")
        assert status == 200
        assert "text/html" in content_type
        assert "okfoo dashboard" in body

        status, content_type, body = _get(port, "/api/status")
        assert status == 200
        assert "application/json" in content_type
        payload = json.loads(body)
        assert payload["concepts"] == 2

        _, _, body = _get(port, "/api/graph")
        graph = json.loads(body)
        assert any(edge["source"] == "two" for edge in graph["edges"])

        _, _, body = _get(port, "/api/concepts")
        assert len(json.loads(body)["concepts"]) == 2

        _, _, body = _get(port, "/api/search?q=caching")
        hits = json.loads(body)["hits"]
        assert hits and hits[0]["title"] == "One"

        status, _, body = _get(port, "/health")
        assert status == 200
        assert json.loads(body)["status"] == "ok"

        status, content_type, body = _get(port, "/metrics")
        assert status == 200
        assert "text/plain" in content_type
        assert "okfoo_concepts 2" in body

        status, _, body = _get(port, "/api/nope")
        assert status == 404
        assert json.loads(body)["error"] == "not found"
    finally:
        server.shutdown()
        server.server_close()
```
