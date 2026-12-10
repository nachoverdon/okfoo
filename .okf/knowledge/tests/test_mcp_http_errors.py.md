---
type: Source
title: test_mcp_http_errors.py
description: Source file tests/test_mcp_http_errors.py (python).
resource: /tests/test_mcp_http_errors.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T16:11:25+00:00'
sources:
- id: source
  resource: /tests/test_mcp_http_errors.py
  title: tests/test_mcp_http_errors.py
  last_modified: '2026-12-10T16:11:25+00:00'
x-okfoo-source-hash: d9490b2a3fe7bf3d5acd1d2c6b3c125725da553b253361d8b0dd286dfc3ab269
---

# Overview

Auto-generated concept for `tests/test_mcp_http_errors.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_mcp_http_errors.py` |
| Bytes | 3570 |
| Lines | 110 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_start` | 15 |
| function | `_request` | 22 |
| function | `_raw_headers` | 48 |
| function | `test_http_error_paths` | 62 |
| function | `test_http_allowed_origin_and_multibundle` | 84 |
| function | `test_loopback_and_origin_helpers` | 104 |

## API Documentation

````text
[module] test_mcp_http_errors

Error-path tests for the HTTP MCP transport.
````

## Content

Excerpt of `tests/test_mcp_http_errors.py` (captured at generation).

```python
"""Error-path tests for the HTTP MCP transport."""

from __future__ import annotations

import http.client
import json
import threading
import urllib.error
import urllib.request
from pathlib import Path

from okfoo.mcp_http import _origin_allowed, is_loopback_host, make_server


def _start(bundle, **kwargs):
    server = make_server(bundle, port=0, **kwargs)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, server.server_address[1]


def _request(
    port: int,
    payload,
    *,
    headers: dict[str, str] | None = None,
    method: str = "POST",
    path: str = "/mcp",
) -> tuple[int, str, str]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = urllib.request.Request(
        f"http://127.0.0.1:{port}{path}",
        data=data,
        method=method,
        headers={"Content-Type": "application/json", **(headers or {})},
    )
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            return (
                response.status,
                response.headers.get("Content-Type", ""),
                response.read().decode(),
            )
    except urllib.error.HTTPError as exc:
        return exc.code, exc.headers.get("Content-Type", ""), exc.read().decode()


def _raw_headers(port: int, headers: list[str]) -> int:
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    connection.putrequest("POST", "/mcp", skip_accept_encoding=True)
    for header in headers:
        name, value = header.split(":", 1)
        connection.putheader(name, value)
    connection.endheaders()
    response = connection.getresponse()
    status = response.status
    response.read()
    connection.close()
    return status


def test_http_error_paths(bundle: Path) -> None:
    server, port = _start(bundle)
    try:
        assert _request(port, None, method="GET", path="/nope")[0] == 405
        assert _request(port, None, method="DELETE")[0] == 204
        assert _request(port, {"jsonrpc": "2.0", "id": 1}, path="/nope")[0] == 404
        assert _request(port, None)[0] == 400
        assert _request(port, 42)[0] == 400
        assert (
            _request(port, [{"jsonrpc": "2.0", "method": "notifications/initialized"}])[
                0
            ]
            == 202
        )
        assert _raw_headers(port, []) == 411
        assert _raw_headers(port, ["Content-Length: nope"]) == 400
        assert _raw_headers(port, ["Content-Length: 2000000"]) == 413
    finally:
        server.shutdown()
        server.server_close()


def test_http_allowed_origin_and_multibundle(bundle: Path) -> None:
    server, port = _start(
        {"main": bundle},
        allowed_origins=("https://app.example",),
    )
    payload = {"jsonrpc": "2.0", "id": 1, "method": "initialize"}
    try:
        status, _, _ = _request(
            port, payload, headers={"Origin": "https://app.example"}
        )
        assert status == 200
        assert (
            _request(port, payload, headers={"Origin": "https://evil.example"})[0]
            == 403
        )
    finally:
        server.shutdown()
        server.server_close()


def test_loopback_and_origin_helpers() -> None:
    assert is_loopback_host("127.0.0.1")
    assert is_loopback_host("localhost")
    assert not is_loopback_host("0.0.0.0")
    assert _origin_allowed("http://localhost:3000", ())
    assert not _origin_allowed("https://evil.example", ())
    assert _origin_allowed("https://app.example", ("https://app.example",))
```
