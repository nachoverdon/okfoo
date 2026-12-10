---
type: Source
title: mcp_http.py
description: Source file src/okfoo/mcp_http.py (python).
resource: /src/okfoo/mcp_http.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T11:50:03+00:00'
sources:
- id: source
  resource: /src/okfoo/mcp_http.py
  title: src/okfoo/mcp_http.py
  last_modified: '2026-12-10T11:50:03+00:00'
x-okfoo-source-hash: 42b8858eb3cdf0007e1b9c988216a7649f2252d58b7020ae25bef91bafb103af
---

# Overview

Auto-generated concept for `src/okfoo/mcp_http.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/mcp_http.py` |
| Bytes | 7355 |
| Lines | 225 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `is_loopback_host` | 33 |
| function | `_origin_allowed` | 39 |
| function | `make_server` | 47 |
| function | `serve_http` | 193 |

## API Documentation

````text
[module] mcp_http

Streamable HTTP transport for the MCP server.

A dependency-free HTTP JSON-RPC endpoint at ``POST /mcp``. Responses use
``application/json`` by default and ``text/event-stream`` when the client asks
for SSE. The transport reuses the same dual-era :func:`okfoo.mcp.handle_request`
logic as stdio.

Security defaults:

* bind to loopback unless a bearer token is configured;
* reject browser origins that are not local unless explicitly allowed;
* cap request bodies at 1 MiB;
* optional bearer-token authentication.

[function] is_loopback_host

Return True for loopback bind hosts.

[function] make_server

Create (but do not start) the HTTP MCP server.

Args:
    bundle: Bundle root exposed to clients.
    host: Bind address.
    port: TCP port (0 selects a free port).
    token: Optional bearer token required on every request.
    allowed_origins: Extra browser origins allowed in addition to localhost.

Returns:
    A configured :class:`ThreadingHTTPServer`.

[function] serve_http

Serve the MCP HTTP transport until interrupted.
````

## Content

Excerpt of `src/okfoo/mcp_http.py` (captured at generation).

```python
"""Streamable HTTP transport for the MCP server.

A dependency-free HTTP JSON-RPC endpoint at ``POST /mcp``. Responses use
``application/json`` by default and ``text/event-stream`` when the client asks
for SSE. The transport reuses the same dual-era :func:`okfoo.mcp.handle_request`
logic as stdio.

Security defaults:

* bind to loopback unless a bearer token is configured;
* reject browser origins that are not local unless explicitly allowed;
* cap request bodies at 1 MiB;
* optional bearer-token authentication.
"""

from __future__ import annotations

import json
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import urlparse

from beartype import beartype

from okfoo.mcp import BundleInput, ServerState, handle_request

MAX_BODY_BYTES = 1 * 1024 * 1024
LOCAL_HOSTS = frozenset({"127.0.0.1", "::1", "localhost"})


@beartype
def is_loopback_host(host: str) -> bool:
    """Return True for loopback bind hosts."""
    return host in LOCAL_HOSTS


@beartype
def _origin_allowed(origin: str, allowed_origins: tuple[str, ...]) -> bool:
    if origin in allowed_origins:
        return True
    parsed = urlparse(origin)
    return parsed.hostname in LOCAL_HOSTS


@beartype
def make_server(
    bundle: BundleInput,
    *,
    host: str = "127.0.0.1",
    port: int = 8766,
    token: str | None = None,
    allowed_origins: tuple[str, ...] = (),
) -> ThreadingHTTPServer:
    """Create (but do not start) the HTTP MCP server.

    Args:
        bundle: Bundle root exposed to clients.
        host: Bind address.
        port: TCP port (0 selects a free port).
        token: Optional bearer token required on every request.
        allowed_origins: Extra browser origins allowed in addition to localhost.

    Returns:
        A configured :class:`ThreadingHTTPServer`.
    """
    if isinstance(bundle, dict):
        bundles = {name: path.resolve() for name, path in bundle.items()}
    else:
        bundles = {bundle.name or "default": bundle.resolve()}
    state = ServerState()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return

        def _send(
            self,
            status: int,
            body: bytes,
            content_type: str,
            extra: dict[str, str] | None = None,
        ) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            for key, value in (extra or {}).items():
                self.send_header(key, value)
            self.end_headers()
            if body:
                self.wfile.write(body)

        def _json(self, status: int, payload: Any) -> None:
            self._send(
                status,
                json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                "application/json; charset=utf-8",
            )

        def _authorized(self) -> bool:
            if token:
                header = self.headers.get("Authorization", "")
                expected = f"Bearer {token}"
                if not secrets.compare_digest(header, expected):
                    self._json(
                        401,
                        {"error": "unauthorized"},
                    )
                    return False
            origin = self.headers.get("Origin")
            if origin and not _origin_allowed(origin, allowed_origins):
                self._json(403, {"error": f"origin not allowed: {origin}"})
                return False
            return True

        def do_GET(self) -> None:  # noqa: N802
            if self.path.split("?", 1)[0] == "/health":
                self._json(200, {"status": "ok"})
                return
            self._send(405, b"", "text/plain", {"Allow": "POST, DELETE"})

        def do_DELETE(self) -> None:  # noqa: N802
            self._send(204, b"", "text/plain")

        def do_POST(self) -> None:  # noqa: N802
            if self.path.split("?", 1)[0] != "/mcp":
                self._json(404, {"error": "not found"})
                return
            if not self._authorized():
                return
            length_header = self.headers.get("Content-Length")
            if length_header is None:
                self._json(411, {"error": "Content-Length required"})
                return
            try:
                length = int(length_header)
            except ValueError:
                self._json(400, {"error": "invalid Content-Length"})
                return
            if length < 0 or length > MAX_BODY_BYTES:
                self._json(413, {"error": "request body too large"})
                return
            raw = self.rfile.read(length)
            try:
                payload = json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                self._json(
                    400,
                    {
                        "jsonrpc": "2.0",
                        "id": None,
                        "error": {"code": -32700, "message": f"parse error: {exc}"},
                    },
                )
                return

            if isinstance(payload, list):
                responses = [
                    response
                    for item in payload
                    if isinstance(item, dict)
                    and (response := handle_request(bundles, item, state=state))
                    is not None
                ]
                response_payload: Any = responses
                if not responses:
                    self._send(202, b"", "text/plain")
                    return
            elif isinstance(payload, dict):
                response = handle_request(bundles, payload, state=state)
                if response is None:
                    self._send(202, b"", "text/plain")
                    return
                response_payload = response
            else:
                self._json(400, {"error": "request must be an object or array"})
                return

            accept = self.headers.get("Accept", "")
            if "text/event-stream" in accept:
                body = (
                    "event: message\n"
                    f"data: {json.dumps(response_payload, ensure_ascii=False)}\n\n"
                ).encode()
                self._send(200, body, "text/event-stream")
            else:
                self._json(200, response_payload)

    return ThreadingHTTPServer((host, port), Handler)


@beartype
def serve_http(
    bundle: BundleInput,
    *,
    host: str = "127.0.0.1",
    port: int = 8766,
    token: str | None = None,
    allowed_origins: tuple[str, ...] = (),
) -> None:
    """Serve the MCP HTTP transport until interrupted."""
    server = make_server(
        bundle,
        host=host,
        port=port,
        token=token,
        allowed_origins=allowed_origins,
    )
    auth = "bearer token" if token else "no token"
    print(f"okfoo MCP HTTP: http://{host}:{port}/mcp ({auth})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


__all__ = [
    "LOCAL_HOSTS",
    "MAX_BODY_BYTES",
    "is_loopback_host",
    "make_server",
    "serve_http",
]
```
