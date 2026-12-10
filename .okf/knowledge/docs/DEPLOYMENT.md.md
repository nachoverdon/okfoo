---
type: Document
title: DEPLOYMENT.md
description: Document file docs/DEPLOYMENT.md (markdown).
resource: /docs/DEPLOYMENT.md
tags:
- markdown
- document
generated:
  by: okfoo/scanner
  at: '2026-12-10T11:52:38+00:00'
sources:
- id: source
  resource: /docs/DEPLOYMENT.md
  title: docs/DEPLOYMENT.md
  last_modified: '2026-12-10T11:52:38+00:00'
x-okfoo-source-hash: f7e4fe230d64826217ad4bd9822c0063cfc7c44cedbcd89bcf993be129915fd2
---

# Overview

Auto-generated concept for `docs/DEPLOYMENT.md`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Document |
| Language | markdown |
| Path | `docs/DEPLOYMENT.md` |
| Bytes | 3719 |
| Lines | 141 |

## Content

Excerpt of `docs/DEPLOYMENT.md` (captured at generation).

```markdown
# Deployment

`okfoo` runs as a local CLI, an MCP stdio server, or a small read-only
dashboard. This page covers the common deployment shapes.

## Local install

```bash
uv tool install okfoo
# or
pipx install okfoo
```

Optional extras:

```bash
pip install 'okfoo[docs]'       # PDF/DOCX/XLSX/PPTX/HTML import
pip install 'okfoo[semantic]'   # sentence-transformers embeddings
pip install 'okfoo[onnx]'       # ONNX Runtime MiniLM embeddings
```

ONNX models cache under `~/.cache/okfoo/onnx-minilm` (override with
`OKFOO_ONNX_CACHE`).

## MCP over stdio

Point an MCP client at the bundle:

```json
{
  "mcpServers": {
    "okfoo": {
      "command": "okfoo",
      "args": ["mcp", "--bundle", ".okf/knowledge"]
    }
  }
}
```

`okfoo agent apply` writes project-local configuration for Cursor, Claude Code
and Codex. Any stdio MCP client can use the same command; Stage 5.1 adds
explicit compatibility tests for Antigravity and OpenCode.

The server supports both legacy `2024-11-05` and modern `2026-07-28` eras. The
first request selects the era (`initialize` for legacy, a request with `_meta`
for modern).

## MCP over HTTP

For clients or platforms that prefer HTTP over stdio:

```bash
export OKFOO_MCP_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
okfoo mcp --http --host 0.0.0.0 --port 8766 --token "$OKFOO_MCP_TOKEN"
```

- `POST /mcp` accepts JSON-RPC (single object or batch); `GET /health` is a
  liveness probe.
- Responses are `application/json`, or SSE when `Accept: text/event-stream`.
- Non-loopback binds require a token (or explicit
  `--allow-unauthenticated`).
- Browser origins must be local or listed with `--allow-origin`.

## Multi-bundle serving

```bash
okfoo mcp \
  --bundle main=.okf/knowledge \
  --bundle docs=docs/.okf/knowledge
```

Tools accept an optional `bundle` argument (`main`, `docs`, ...); the first
bundle is the default. This works over stdio and HTTP.

## Dashboard

```bash
okfoo dashboard --bundle .okf/knowledge --host 127.0.0.1 --port 8765
```

Endpoints: `/`, `/api/status`, `/api/concepts`, `/api/graph`,
`/api/search?q=`. Bind to `127.0.0.1` unless you put an authenticating proxy in
front.

## Docker

Build:

```bash
docker build -t okfoo .
```

Dashboard (mount the repository at `/work`):

```bash
docker run --rm -p 8765:8765 \
  --user "$(id -u):$(id -g)" \
  -v "$PWD:/work" -w /work \
  okfoo dashboard --host 0.0.0.0 --port 8765
```

MCP over stdio:

```bash
docker run --rm -i \
  --user "$(id -u):$(id -g)" \
  -v "$PWD:/work" -w /work \
  okfoo mcp --bundle .okf/knowledge
```

CLI:

```bash
docker run --rm --user "$(id -u):$(id -g)" \
  -v "$PWD:/work" -w /work okfoo validate --strict
```

The image defaults to UID `10001`. For mounted repositories, pass
`--user "$(id -u):$(id -g)"` so `.okfoo`/`.okf` writes stay owned by you.
Without it, a read-only validation may still work if the mount is readable,
but cache writes fail.

## CI

- `okfoo validate --strict --manifest okf-base.yaml`
- `okfoo sync --full --quiet && git diff --exit-code -- .okf/knowledge`
- `okfoo eval --golden benchmarks/golden_self.json --min-recall 0.9 ...`

The repository's own workflows show the full setup: `.github/workflows/ci.yml`,
`nightly.yml`, `release.yml` and `docs.yml`.

## Health checks

- `okfoo doctor` checks the manifest, bundle, conformance, Git hook, vector
  index and staleness.
- The dashboard exposes `/health` (liveness/readiness) and `/metrics`
  (Prometheus text: concepts, edges, stale concepts).
- The Docker image has a `HEALTHCHECK` against the dashboard `/health`
  endpoint.
- The `SBOM` workflow publishes an SPDX JSON artifact; Dependabot tracks pip,
  Docker and GitHub Actions updates; see `SECURITY.md`.
```
