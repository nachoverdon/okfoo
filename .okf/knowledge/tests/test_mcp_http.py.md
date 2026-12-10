---
type: Source
title: test_mcp_http.py
description: Source file tests/test_mcp_http.py (python).
resource: /tests/test_mcp_http.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T11:45:49+00:00'
sources:
- id: source
  resource: /tests/test_mcp_http.py
  title: tests/test_mcp_http.py
  last_modified: '2026-12-10T11:45:49+00:00'
x-okfoo-source-hash: 172a3600cd306eede267fe63a14d70b2f8aad4c963d3dade3379cee4426765b6
---

# Overview

Auto-generated concept for `tests/test_mcp_http.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_mcp_http.py` |
| Bytes | 5151 |
| Lines | 170 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_request` | 14 |
| function | `_start` | 40 |
| function | `test_http_initialize_and_health` | 47 |
| function | `test_http_modern_discover` | 65 |
| function | `test_http_notification_returns_202` | 88 |
| function | `test_http_sse` | 101 |
| function | `test_http_bearer_token` | 117 |
| function | `test_http_origin_checks` | 137 |
| function | `test_http_batch` | 154 |

## API Documentation

````text
[module] test_mcp_http

Tests for the streamable HTTP MCP transport.
````

## Content

Excerpt of `tests/test_mcp_http.py` (captured at generation).

```python
"""Tests for the streamable HTTP MCP transport."""

from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from pathlib import Path

from okfoo.mcp_http import make_server


def _request(
    port: int,
    payload: dict | list | None,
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


def _start(bundle: Path, **kwargs) -> tuple[object, int]:
    server = make_server(bundle, port=0, **kwargs)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, server.server_address[1]


def test_http_initialize_and_health(bundle: Path) -> None:
    server, port = _start(bundle)
    try:
        status, content_type, body = _request(
            port, {"jsonrpc": "2.0", "id": 1, "method": "initialize"}
        )
        assert status == 200
        assert "application/json" in content_type
        assert json.loads(body)["result"]["protocolVersion"] == "2024-11-05"

        status, _, body = _request(port, None, method="GET", path="/health")
        assert status == 200
        assert json.loads(body)["status"] == "ok"
    finally:
        server.shutdown()
        server.server_close()


def test_http_modern_discover(bundle: Path) -> None:
    server, port = _start(bundle)
    meta = {
        "io.modelcontextprotocol/protocolVersion": "2026-07-28",
        "io.modelcontextprotocol/clientCapabilities": {},
    }
    try:
        status, _, body = _request(
            port,
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "server/discover",
                "params": {"_meta": meta},
            },
        )
        assert status == 200
        assert json.loads(body)["result"]["resultType"] == "complete"
    finally:
        server.shutdown()
        server.server_close()


def test_http_notification_returns_202(bundle: Path) -> None:
    server, port = _start(bundle)
    try:
        status, _, body = _request(
            port, {"jsonrpc": "2.0", "method": "notifications/initialized"}
        )
        assert status == 202
        assert body == ""
    finally:
        server.shutdown()
        server.server_close()


def test_http_sse(bundle: Path) -> None:
    server, port = _start(bundle)
    try:
        status, content_type, body = _request(
            port,
            {"jsonrpc": "2.0", "id": 1, "method": "initialize"},
            headers={"Accept": "text/event-stream"},
        )
        assert status == 200
        assert "text/event-stream" in content_type
        assert body.startswith("event: message\n")
    finally:
        server.shutdown()
        server.server_close()


def test_http_bearer_token(bundle: Path) -> None:
    server, port = _start(bundle, token="secret")
    payload = {"jsonrpc": "2.0", "id": 1, "method": "initialize"}
    try:
        status, _, _ = _request(port, payload)
        assert status == 401
        status, _, _ = _request(
            port, payload, headers={"Authorization": "Bearer wrong"}
        )
        assert status == 401
        status, _, body = _request(
            port, payload, headers={"Authorization": "Bearer secret"}
        )
        assert status == 200
        assert json.loads(body)["result"]["protocolVersion"] == "2024-11-05"
    finally:
        server.shutdown()
        server.server_close()


def test_http_origin_checks(bundle: Path) -> None:
    server, port = _start(bundle)
    payload = {"jsonrpc": "2.0", "id": 1, "method": "initialize"}
    try:
        status, _, _ = _request(
            port, payload, headers={"Origin": "https://evil.example"}
        )
        assert status == 403
        status, _, _ = _request(
            port, payload, headers={"Origin": "http://localhost:3000"}
        )
        assert status == 200
    finally:
        server.shutdown()
        server.server_close()


def test_http_batch(bundle: Path) -> None:
    server, port = _start(bundle)
    try:
        status, _, body = _request(
            port,
            [
                {"jsonrpc": "2.0", "id": 1, "method": "initialize"},
                {"jsonrpc": "2.0", "id": 2, "method": "ping"},
            ],
        )
        assert status == 200
        payload = json.loads(body)
        assert isinstance(payload, list)
        assert {item["id"] for item in payload} == {1, 2}
    finally:
        server.shutdown()
        server.server_close()
```
