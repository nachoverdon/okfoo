---
type: Source
title: dashboard.py
description: Source file src/okfoo/dashboard.py (python).
resource: /src/okfoo/dashboard.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T11:52:38+00:00'
sources:
- id: source
  resource: /src/okfoo/dashboard.py
  title: src/okfoo/dashboard.py
  last_modified: '2026-12-10T11:52:38+00:00'
x-okfoo-source-hash: 40e06e6bcf696af74a25ae274c2b30e971973f5927c616c20f12cfa10d4cf62f
okf_id: okf_a810c09cd33a41b6e22e28cacf278a51
---

# Overview

Auto-generated concept for `src/okfoo/dashboard.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/dashboard.py` |
| Bytes | 11714 |
| Lines | 329 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_concept_nodes` | 32 |
| function | `_path_field_values` | 48 |
| function | `build_graph` | 64 |
| function | `build_status` | 107 |
| class | `_Handler` | 198 |
| method | `_Handler.log_message` | 201 |
| method | `_Handler._send` | 205 |
| method | `_Handler._json` | 212 |
| method | `_Handler.do_GET` | 219 |
| function | `make_server` | 292 |
| function | `serve` | 311 |

## API Documentation

````text
[module] dashboard

Read-only web dashboard for an OKF bundle.

A dependency-free ``http.server`` app with a tiny JSON API and a single-page
HTML view: status, concept list, bundle graph and lexical search. It is meant
for local inspection only (bind to localhost by default).

[function] build_graph

Build the bundle graph from links and path fields (v0.3 §6.4).

[function] build_status

Return dashboard status data.

[function] make_server

Create the dashboard server without starting it.

Args:
    bundle: Bundle root.
    host: Bind address.
    port: TCP port (0 selects a free port).

Returns:
    A configured :class:`ThreadingHTTPServer`.

[function] serve

Serve the dashboard until interrupted.

Args:
    bundle: Bundle root.
    host: Bind address (localhost by default).
    port: TCP port.
````

## Content

Excerpt of `src/okfoo/dashboard.py` (captured at generation).

```python
"""Read-only web dashboard for an OKF bundle.

A dependency-free ``http.server`` app with a tiny JSON API and a single-page
HTML view: status, concept list, bundle graph and lexical search. It is meant
for local inspection only (bind to localhost by default).
"""

from __future__ import annotations

import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from beartype import beartype

from okfoo.parser import load_bundle
from okfoo.search import search as search_concepts
from okfoo.spec import Concept, resolve_target

_MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
_PATH_FIELDS = (
    "resource",
    "computation",
    "superseded_by",
)


@beartype
def _concept_nodes(concepts: list[Concept]) -> list[dict[str, Any]]:
    return [
        {
            "id": c.concept_id,
            "title": c.title or (c.path.stem if c.path else c.type),
            "type": c.type,
            "status": c.status,
            "trust": c.trust_tier().value,
            "stale": c.is_stale,
            "tags": list(c.tags),
        }
        for c in concepts
    ]


@beartype
def _path_field_values(concept: Concept) -> list[str]:
    values: list[str] = []
    for key in _PATH_FIELDS:
        raw = concept.frontmatter.get(key)
        if isinstance(raw, str):
            values.append(raw)
    for source in concept.sources:
        values.append(source.resource)
    if concept.executor is not None:
        values.append(concept.executor.resource)
    if concept.attester is not None:
        values.append(concept.attester.resource)
    return values


@beartype
def build_graph(concepts: list[Concept], root: Path) -> dict[str, Any]:
    """Build the bundle graph from links and path fields (v0.3 §6.4)."""
    known = {c.resolve().as_posix() for c in [c.path for c in concepts if c.path]}
    by_path = {c.path.resolve().as_posix(): c for c in concepts if c.path}
    edges: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()

    def add_edge(source: Concept, target_path: Path) -> None:
        target = by_path.get(target_path.as_posix())
        if target is None or target.concept_id is None or source.concept_id is None:
            return
        key = (source.concept_id, target.concept_id)
        if key in seen:
            return
        seen.add(key)
        edges.append({"source": source.concept_id, "target": target.concept_id})

    for concept in concepts:
        if concept.path is None:
            continue
        for match in _MD_LINK_RE.finditer(concept.body):
            resolved = resolve_target(
                match.group(1), source_file=concept.path, bundle_root=root
            )
            if (
                resolved is not None
                and resolved[0] == "in-bundle"
                and resolved[1] is not None
            ):
                add_edge(concept, resolved[1].resolve())
        for value in _path_field_values(concept):
            resolved = resolve_target(value, source_file=concept.path, bundle_root=root)
            if (
                resolved is not None
                and resolved[0] == "in-bundle"
                and resolved[1] is not None
            ):
                add_edge(concept, resolved[1].resolve())

    return {"nodes": _concept_nodes(concepts), "edges": edges, "known": sorted(known)}


@beartype
def build_status(concepts: list[Concept], root: Path) -> dict[str, Any]:
    """Return dashboard status data."""
    by_type: dict[str, int] = {}
    by_trust: dict[str, int] = {}
    stales = 0
    for concept in concepts:
        by_type[concept.type] = by_type.get(concept.type, 0) + 1
        trust = concept.trust_tier().value
        by_trust[trust] = by_trust.get(trust, 0) + 1
        if concept.is_stale:
            stales += 1
    return {
        "bundle": str(root),
        "concepts": len(concepts),
        "edges": len(build_graph(concepts, root)["edges"]),
        "stale": stales,
        "by_type": dict(sorted(by_type.items())),
        "by_trust": dict(sorted(by_trust.items())),
    }


_HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>okfoo dashboard</title>
<style>
  :root { color-scheme: dark; }
  body { margin: 0; font: 15px/1.5 ui-sans-serif, system-ui, sans-serif;
         background: #0f1115; color: #e6e6e6; }
  header { padding: 20px 24px; border-bottom: 1px solid #262a33; }
  h1 { margin: 0 0 4px; font-size: 20px; }
  main { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; padding: 24px; }
  section { background: #151820; border: 1px solid #262a33; border-radius: 10px; padding: 16px; }
  input { width: 100%; box-sizing: border-box; padding: 10px 12px; border-radius: 8px;
          border: 1px solid #333947; background: #0f1115; color: inherit; }
  .muted { color: #8b93a1; }
  .hit { padding: 8px 0; border-bottom: 1px solid #222732; }
  .hit b { color: #8fd0ff; }
  code { background: #0f1115; padding: 1px 5px; border-radius: 4px; }
  @media (max-width: 900px) { main { grid-template-columns: 1fr; } }
</style>
</head>
<body>
<header>
  <h1>okfoo dashboard</h1>
  <div class="muted" id="status">loading…</div>
</header>
<main>
  <section>
    <h2>Search</h2>
    <input id="query" placeholder="Search concepts…" autofocus>
    <div id="results"></div>
  </section>
  <section>
    <h2>Concepts</h2>
    <div id="concepts" class="muted">loading…</div>
  </section>
</main>
<script>
const get = async (path) => (await fetch(path)).json();
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
(async () => {
  const status = await get('/api/status');
  document.getElementById('status').textContent =
    `${status.concepts} concepts · ${status.edges} edges · ${status.stale} stale`;
  const graph = await get('/api/graph');
  document.getElementById('concepts').innerHTML = graph.nodes.map(n =>
    `<div class="hit"><b>${esc(n.title)}</b> <span class="muted">${esc(n.type)} · ${esc(n.trust)}${n.stale ? ' · stale' : ''}</span><br><code>${esc(n.id)}</code></div>`
  ).join('');
})();
const input = document.getElementById('query');
let timer;
input.addEventListener('input', () => {
  clearTimeout(timer);
  timer = setTimeout(async () => {
    const q = input.value.trim();
    if (!q) { document.getElementById('results').innerHTML = ''; return; }
    const data = await get('/api/search?q=' + encodeURIComponent(q));
    document.getElementById('results').innerHTML = data.hits.map(h =>
      `<div class="hit"><b>${esc(h.title)}</b> <span class="muted">(${h.score.toFixed(3)})</span><br>${esc(h.snippet)}</div>`
    ).join('') || '<div class="muted">no results</div>';
  }, 120);
});
</script>
</body>
</html>
"""


class _Handler(BaseHTTPRequestHandler):
    bundle: Path

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        # Keep the console quiet; the dashboard is a local inspection tool.
        return

    def _send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self, payload: Any, status: int = 200) -> None:
        self._send(
            status,
            json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            "application/json; charset=utf-8",
        )

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path
        try:
            if path == "/":
                self._send(200, _HTML.encode("utf-8"), "text/html; charset=utf-8")
                return
            if path == "/health":
                self._json({"status": "ok"})
                return
            if path == "/metrics":
                concepts = load_bundle(self.bundle)
                stats = build_status(concepts, self.bundle)
                lines = [
                    "# HELP okfoo_concepts Number of concepts in the bundle.",
                    "# TYPE okfoo_concepts gauge",
                    f"okfoo_concepts {stats['concepts']}",
                    "# HELP okfoo_edges Number of bundle graph edges.",
                    "# TYPE okfoo_edges gauge",
                    f"okfoo_edges {stats['edges']}",
                    "# HELP okfoo_stale_concepts Concepts past stale_after.",
                    "# TYPE okfoo_stale_concepts gauge",
                    f"okfoo_stale_concepts {stats['stale']}",
                ]
                self._send(
                    200,
                    ("\n".join(lines) + "\n").encode(),
                    "text/plain; version=0.0.4; charset=utf-8",
                )
                return
            if path == "/api/status":
                concepts = load_bundle(self.bundle)
                self._json(build_status(concepts, self.bundle))
                return
            if path == "/api/concepts":
                concepts = load_bundle(self.bundle)
                self._json({"concepts": _concept_nodes(concepts)})
                return
            if path == "/api/graph":
                concepts = load_bundle(self.bundle)
                self._json(build_graph(concepts, self.bundle))
                return
            if path == "/api/search":
                query = parse_qs(parsed.query).get("q", [""])[0]
                concepts = load_bundle(self.bundle)
                hits = search_concepts(
                    concepts,
                    query,
                    top_k=20,
                    cache_path=self.bundle / ".okfoo" / "bm25.json",
                )
                self._json(
                    {
                        "query": query,
                        "hits": [
                            {
                                "path": h.path,
                                "title": h.title,
                                "score": h.score,
                                "channel": h.channel,
                                "snippet": h.snippet,
                            }
                            for h in hits
                        ],
                    }
                )
                return
            self._json({"error": "not found"}, status=404)
        except Exception as exc:  # noqa: BLE001 - surface as JSON error
            self._json({"error": str(exc)}, status=500)


@beartype
def make_server(
    bundle: Path, *, host: str = "127.0.0.1", port: int = 8765
) -> ThreadingHTTPServer:
    """Create the dashboard server without starting it.

    Args:
        bundle: Bundle root.
        host: Bind address.
        port: TCP port (0 selects a free port).

    Returns:
        A configured :class:`ThreadingHTTPServer`.
    """
    bundle = bundle.resolve()
    handler = type("OkfooHandler", (_Handler,), {"bundle": bundle})
    return ThreadingHTTPServer((host, port), handler)


@beartype
def serve(bundle: Path, *, host: str = "127.0.0.1", port: int = 8765) -> None:
    """Serve the dashboard until interrupted.

    Args:
        bundle: Bundle root.
        host: Bind address (localhost by default).
        port: TCP port.
    """
    server = make_server(bundle, host=host, port=port)
    print(f"okfoo dashboard: http://{host}:{port}  (bundle: {bundle.resolve()})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


__all__ = ["build_graph", "build_status", "make_server", "serve"]
```
