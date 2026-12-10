---
type: Document
title: ROADMAP.md
description: Document file docs/ROADMAP.md (markdown).
resource: /docs/ROADMAP.md
tags:
- markdown
- document
generated:
  by: okfoo/scanner
  at: '2026-12-10T14:55:14+00:00'
sources:
- id: source
  resource: /docs/ROADMAP.md
  title: docs/ROADMAP.md
  last_modified: '2026-12-10T14:55:14+00:00'
x-okfoo-source-hash: 884527bc5d8baf93040e5d31dba591969dfc69e404f7e6cfb7110470b8e69073
---

# Overview

Auto-generated concept for `docs/ROADMAP.md`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Document |
| Language | markdown |
| Path | `docs/ROADMAP.md` |
| Bytes | 5751 |
| Lines | 147 |

## Content

Excerpt of `docs/ROADMAP.md` (captured at generation).

```markdown
# Roadmap

Current release: **v1.1.0** (OKF v0.3, sync filters, agent skills, stable public API).

This page records the planned stages. It is a direction, not a contract; items
move between releases as measurements and feedback dictate.

## Stage 4 — Ecosystem & Scale (`v0.4.0`)

**Theme:** prove the tool on large repositories, make semantic retrieval real,
and let others extend it safely.

### 4.1 Real semantic retrieval

- ONNX Runtime + tokenizers embedder with a pinned MiniLM model, checksum and
  local cache (no `torch` required).
- `sentence-transformers` remains an alternative backend.
- `benchmarks/golden_semantic.json` with natural-language queries.
- Weekly semantic evaluation with recorded Recall@K / MRR / NDCG.
- RRF weight, chunk size and overlap tuning from measured results.
- `doctor` checks for the model cache and optional extras.

### 4.2 Scale envelope and the HNSW decision

- Benchmarks on roughly 1k / 10k / 50k-file repositories.
- Profile YAML parsing, AST/doc extraction, BM25, exact cosine and validation.
- Thread vs. process tuning for `--jobs`; per-file validation cache if needed.
- Optional HNSW backend **only if** measurements cross agreed thresholds.
- `docs/SCALING.md` with the measured envelope and guidance.

### 4.3 Import sources and safety

- `okfoo add --url URL` with SSRF protection, redirect/size/time limits and
  provenance.
- EPUB and IPYNB importers.
- **MOBI/AZW/AZW3 via an optional Calibre `ebook-convert` path** — no new
  bundled parser and no license-unclear dependency; clear error when Calibre
  is absent.
- Chunk overlap, table/code-aware boundaries and deduplication.

### 4.4 Plugin API

- Entry-point groups for importers, embedders and MCP tools
  (`okfoo.plugins`), with a versioned protocol.
- Example plugin under `examples/plugins/`.
- Plugin failures isolated and surfaced by `doctor`.

### 4.5 Distribution polish

- Docker image for `okfoo mcp` and `okfoo dashboard`.
- Cache the semantic model in CI.
- Deployment guide for stdio, dashboard and containers.

### 4.6 Documentation-aware code extraction

Today the generator extracts symbol names and a source excerpt, but not the
doc comments that JavaDoc/GoDoc/JSDoc/Rustdoc users rely on.

- Python docstrings (module/class/function/method).
- GoDoc `//` blocks, JSDoc `/** ... */`, Javadoc `/** ... */`, Rust `///`.
- Include extracted documentation in generated concepts under
  `## API Documentation`, bounded per symbol.
- Optional per-symbol `API` concepts (`--api-concepts`) for files at or above
  `--api-min-lines`, with matched documentation, a bounded snippet and
  provenance back to the source file.

## Stage 4 status (master)

- **4.1** ONNX MiniLM backend, semantic golden set and weekly gate — implemented.
- **4.2** scale harness, measurements and HNSW decision — implemented.
- **4.3** MOBI/AZW via Calibre, IPYNB, EPUB, URL import with SSRF checks — implemented.
- **4.4** plugin API (importers, embedders, MCP tools), example plugin and
  `doctor` reporting — implemented.
- **4.5** Docker image, deployment guide and extras/model-cache checks — implemented.
- **4.6** doc-comment extraction and opt-in per-symbol `API` concepts
  (`okfoo sync --api-concepts`) — implemented.

## Stage 5 — Operational hardening (`v0.5.0`)

### 5.1 MCP compatibility matrix

Test and document real-client behavior for:

- Cursor
- Claude Code
- Codex
- **Antigravity**
- **OpenCode**

Include protocol negotiation, modern `_meta` requirements, Skills capability,
and a smoke test per client where a headless mode exists.

Status: config adapters and protocol-level coverage exist for all five; real
client smoke tests remain. See `docs/COMPATIBILITY.md`.

### 5.2 Transports

- Optional HTTP/SSE transport alongside stdio.
- Authentication and origin checks for non-local deployments.

Status: `okfoo mcp --http` implemented (JSON/SSE, bearer token, origin checks,
`/health`, loopback default). See `docs/DEPLOYMENT.md`.

### 5.3 Multi-bundle serving

- Serve several bundles from one process with per-bundle selection.
- Bundle-level status and validation.

Status: `okfoo mcp --bundle [NAME=]DIR` implemented for stdio and HTTP;
tools take an optional `bundle` argument.

### 5.4 Operations

- Structured logs and metrics.
- Docker image and health checks.
- SBOM, dependency pinning and a security review.

Status: dashboard `/health` and Prometheus `/metrics`, Docker health check,
SPDX SBOM workflow, Dependabot and `SECURITY.md` implemented.

## Stage 6 — 1.0 stabilization

- Freeze the public library API and plugin API; add a deprecation policy.
- Performance and coverage budgets in CI; property-based parser/spec tests.
- Cross-platform CI (macOS/Windows) and a docs audit.
- Security policy, release cadence and upgrade guide.

Status (1.0): the stable names are frozen by `tests/data/public_api.json` and
documented in `docs/API.md`; `docs/DEPRECATION.md` defines the compatibility
window. CI enforces an 85% coverage floor and
`benchmarks/budgets.json`, runs Hypothesis parser/spec properties, and exercises
Linux, macOS and Windows; `tests/test_docs.py` audits links, navigation and CLI
coverage. `SECURITY.md`, `docs/RELEASING.md` and `docs/UPGRADING.md` cover the
security, cadence and upgrade policy.

## Stage 7 — Ecosystem and domain packs (post-1.0)

- Curated OKF domain bundles and templates.
- Connectors for Jira, Confluence, Notion and Google Drive.
- Plugin marketplace and optional hosted indexing/search for teams.

## Non-goals

- A hosted multi-tenant service in Stage 4.
- A graph database; the bundle graph stays computed on demand.
- Replacing the deterministic validator/search engine with an LLM.
- Bundling unmaintained or license-unclear format parsers.
```
