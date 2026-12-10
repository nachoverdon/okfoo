---
type: Document
title: index.md
description: Document file docs/index.md (markdown).
resource: /docs/index.md
tags:
- markdown
- document
generated:
  by: okfoo/scanner
  at: '2026-12-10T13:38:09+00:00'
sources:
- id: source
  resource: /docs/index.md
  title: docs/index.md
  last_modified: '2026-12-10T13:38:09+00:00'
x-okfoo-source-hash: ae40f5a7284fe1084c612abf8271d641f6697296bd9154066c044fde2a08eecf
---

# Overview

Auto-generated concept for `docs/index.md`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Document |
| Language | markdown |
| Path | `docs/index.md` |
| Bytes | 3058 |
| Lines | 88 |

## Content

Excerpt of `docs/index.md` (captured at generation).

```markdown
# okfoo

**An OKF v0.3 knowledge base for Python: generate it from Git, validate it
deterministically, and search it — locally.**

`okfoo` merges the generation, search and agent surface of
[`superops-team/okf`](https://github.com/superops-team/okf) with the
validator/audit/index engine of [`okflint`](https://github.com/mattdav/okflint)
(MIT, credited in [Attribution](https://github.com/nachoverdon/okfoo/blob/master/ATTRIBUTION.md)).

## What it does

- Generates OKF v0.3 concepts from Git, including symbols, doc comments and
  optional per-symbol `API` concepts for large files.
- Validates, audits and indexes bundles deterministically.
- Searches with BM25, optional ONNX/sentence-transformers semantics, RRF and
  grouped results.
- Imports PDF/DOCX/XLSX/PPTX/HTML/EPUB/IPYNB/MOBI and URLs with SSRF guards.
- Serves agents over stdio or HTTP MCP, with config adapters for Cursor,
  Claude Code, Codex, Antigravity and OpenCode.
- Dogfoods its own bundle in CI, with health/metrics, SBOM and security policy.

## Install

```bash
uv tool install okfoo
# or
pip install okfoo
```

Optional extras:

```bash
pip install 'okfoo[docs]'       # PDF/DOCX/XLSX/PPTX/HTML import
pip install 'okfoo[semantic]'   # sentence-transformers embeddings
pip install 'okfoo[onnx]'       # ONNX Runtime MiniLM embeddings
```

## Quick start

```bash
cd /your/repo
okfoo init            # .okf/knowledge + okf-base.yaml (OKF v0.3)
okfoo sync            # generate concepts from the Git tree
okfoo sync --api-concepts  # per-symbol API concepts for large files
okfoo index --apply   # write index.md files
okfoo validate        # conformance gate (exit 0/1)
okfoo search "retry logic"
```

Import documents and keep the bundle fresh:

```bash
okfoo add report.pdf notes.docx data.xlsx
okfoo hook            # post-commit sync, pre-commit validate
okfoo watch           # polling sync
```

Serve it to an agent:

```bash
okfoo mcp --bundle .okf/knowledge
okfoo agent apply     # Cursor / Claude Code / Codex / Antigravity / OpenCode
okfoo dashboard       # http://127.0.0.1:8765
okfoo mcp --http      # streamable HTTP MCP + /health
```

## Learn more

- [CLI reference](CLI.md) — every command and flag.
- [Public API](API.md) — stable library surface.
- [Deprecations](DEPRECATION.md) — compatibility policy.
- [Upgrading](UPGRADING.md) — supported upgrade path.
- [Architecture](ARCHITECTURE.md) — modules and data flow.
- [Performance](PERFORMANCE.md) — benchmarks, caches, HNSW decision.
- [Scaling](SCALING.md) — measured envelope and HNSW decision.
- [Deployment](DEPLOYMENT.md) — stdio, HTTP, dashboard, containers.
- [Client compatibility](COMPATIBILITY.md) — Cursor, Claude Code, Codex,
  Antigravity and OpenCode.
- [Roadmap](ROADMAP.md) — stages through 1.0.
- [Releasing](RELEASING.md) — PyPI trusted publishing.
- [Porting](PORTING.md) — Python vs. Go decision and parity.

## License

MIT. Upstream notices and lineages are in
[`ATTRIBUTION.md`](https://github.com/nachoverdon/okfoo/blob/master/ATTRIBUTION.md)
and `LICENSES/`.
```
