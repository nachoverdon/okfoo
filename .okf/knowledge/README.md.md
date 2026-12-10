---
type: Document
title: README.md
description: Document file README.md (markdown).
resource: /README.md
tags:
- markdown
- document
generated:
  by: okfoo/scanner
  at: '2026-12-10T13:38:09+00:00'
sources:
- id: source
  resource: /README.md
  title: README.md
  last_modified: '2026-12-10T13:38:09+00:00'
x-okfoo-source-hash: 2f9f26a7463bb2569706408e1edffd82b319338de7805640acf8228e0307dc36
okf_id: okf_aa4500633ef9eea823c6822211006200
---

# Overview

Auto-generated concept for `README.md`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Document |
| Language | markdown |
| Path | `README.md` |
| Bytes | 10789 |
| Lines | 257 |

## Content

Excerpt of `README.md` (captured at generation).

```markdown
# okfoo

[![CI](https://github.com/nachoverdon/okfoo/actions/workflows/ci.yml/badge.svg?branch=master)](https://github.com/nachoverdon/okfoo/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/okfoo.svg)](https://pypi.org/project/okfoo/)
[![Python](https://img.shields.io/pypi/pyversions/okfoo.svg)](https://pypi.org/project/okfoo/)
[![Docs](https://img.shields.io/badge/docs-nachoverdon.github.io%2Fokfoo-2ea44f)](https://nachoverdon.github.io/okfoo/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**An OKF v0.3 knowledge base for Python: generate it from Git, validate it
deterministically, and search it — locally.**

---

## Install

```bash
# Recommended
uv tool install okfoo

# Or from a checkout
git clone <this-repo> okfoo && cd okfoo
uv sync --all-extras
```

Optional extras:

```bash
uv pip install 'okfoo[docs]'       # PDF / DOCX / XLSX / PPTX / HTML import
# MOBI/AZW import uses Calibre's external ebook-convert (not bundled)
uv pip install 'okfoo[semantic]'   # sentence-transformers semantic search
uv pip install 'okfoo[onnx]'       # ONNX Runtime MiniLM (lighter than torch)
```

---

## Quick start

```bash
cd /your/repo
okfoo init            # .okf/knowledge + okf-base.yaml (OKF v0.3)
okfoo sync            # generate concepts from the Git tree
okfoo sync --api-concepts  # also emit per-symbol API concepts
okfoo index --apply   # write index.md files
okfoo validate        # conformance gate (exit 0/1)
okfoo search "retry logic"
```

Import real documents:

```bash
okfoo add report.pdf notes.docx data.xlsx
okfoo add --url https://example.com/report.html
```

Keep the bundle fresh on every commit:

```bash
okfoo hook            # installs .git/hooks/post-commit
```

Watch while you work, and capture durable knowledge:

```bash
okfoo watch                          # polling sync
okfoo note --title "Retry policy" --body "Use exponential backoff." --key n1
okfoo log --entry "Decided on retry strategy." --key l1
```

Serve it to an agent over MCP:

```bash
okfoo mcp --bundle .okf/knowledge
```

Build a persistent vector index and evaluate retrieval:

```bash
okfoo vector index                 # MiniLM when installed, hash fallback
okfoo search "retry logic" --semantic
okfoo eval --golden golden.json --compare
```

Install agent config and open the dashboard:

```bash
okfoo agent apply                  # Cursor / Claude Code / Codex / Antigravity / OpenCode
okfoo dashboard --port 8765        # http://127.0.0.1:8765
okfoo mcp --http --port 8766       # streamable HTTP + /health
```

---

## Commands

| Command | What it does |
| --- | --- |
| `okfoo init` | Create `.okf/knowledge`, a v0.3 `okf-base.yaml`, and a root `index.md`. |
| `okfoo sync` / `okfoo scan` | Generate concepts from the Git tree; incremental by default; `--api-concepts` for per-symbol concepts. |
| `okfoo watch` | Poll the working tree and sync on change (`--once` for CI). |
| `okfoo add <files> \| --url URL` | Import local documents or an http(s) URL. |
| `okfoo note` / `feedback` / `log` | Durable capture (idempotent, size-limited). |
| `okfoo prune` | Remove generated concepts whose source file disappeared. |
| `okfoo validate` / `okfoo lint` | Normative v0.3 conformance gate (exit 0/1). |
| `okfoo validate-manifest` | Validate a manifest's structure alone (exit 0/2). |
| `okfoo audit` | Inventory and descriptive diagnostics (always exit 0). |
| `okfoo index` | Generate OKF §8 `index.md` files (dry-run by default). |
| `okfoo search <q>` | BM25 search, `--semantic` for hybrid RRF, `--group-by`. |
| `okfoo vector index\|status\|rebuild` | Build/inspect a vector index (`--incremental` reuses vectors). |
| `okfoo eval --golden <file>` | Score retrieval: Recall@K, Precision, MRR, NDCG. |
| `okfoo status` | Concept counts, types and staleness. |
| `okfoo doctor` | Health checks: manifest, bundle, conformance, hook, index. |
| `okfoo manifest` | Metadata-only listing, filters, `--for-path`, `--stale-refs`. |
| `okfoo context --refs <ids>` | Read full concepts by stable ID or path. |
| `okfoo graph` | Export the bundle graph as JSON, DOT or Mermaid. |
| `okfoo export` | Export concepts as JSON or JSONL. |
| `okfoo mcp` | Dual-era MCP server: legacy + modern tools, resources and skills. |
| `okfoo dashboard` | Local read-only web dashboard, `/health`, `/metrics` + JSON API. |
| `okfoo agent plan\|apply\|status\|remove` | Project-local MCP config for Cursor/Claude/Codex/Antigravity/OpenCode. |
| `okfoo hook` | Install/remove a hook: `post-commit` syncs, `pre-commit` validates. |
| `okfoo identity ensure\|resolve` | Stable `okf_id` migration and resolution. |
| `okfoo memory queue\|check\|review` | Temporal-memory review and duplicate detection. |

---

## What v0.3 support means

`okfoo` implements the three-stage model inherited from okflint:

1. **OKF core** — hardcoded conformance (§11): frontmatter parses, reserved
   files obey §8/§9, dot-paths are not concepts.
2. **Profile** — your `okf-base.yaml` taxonomy: required/optional fields and
   controlled vocabularies.
3. **Hygiene** — opt-in stricter checks (broken links, unknown fields, legacy
   forms, stale content, untyped Markdown).

It also models the v0.3 consumer rules the generator/search side needs:

- **Provenance** — `sources`, credibility signals, footnotes.
- **Trust** — `generated`/`verified` and the three trust tiers; only *current*
  verification events count (§5.3).
- **Lifecycle** — `status`, `superseded_by`, `stale_after`.
- **Attested computations** — `runtime`, `parameters`, `executor`, `attester`.
- **Paths** — bundle-relative vs. file-relative resolution (§6).

---

## Architecture

```
src/okfoo/
├── cli.py        # unified CLI
├── spec.py       # v0.3 model: sources, trust, lifecycle, actors, timestamps
├── parser.py     # concept parse/serialize (round-trip, unknown keys kept)
├── scanner.py    # bundle walk, frontmatter, links (from okflint)
├── manifest.py   # okf-base.yaml (from okflint)
├── validate.py   # three-stage v0.3 validator (from okflint)
├── audit.py      # inventory/diagnostics (from okflint)
├── cohesion.py   # split/cohesion analysis (from okflint)
├── index.py      # index.md generation (from okflint)
├── vault.py      # multi-bundle vault (from okflint)
├── generate.py   # Git scan → concepts (symbols, docs, excerpts), sync, hook
├── watch.py      # polling watcher
├── importer.py   # document → Markdown, heading-aware chunks
├── capture.py    # idempotent note/feedback/log writes
├── search.py     # BM25, optional semantic, weighted RRF, grouping
├── embeddings.py # MiniLM (optional) + deterministic hashing fallback
├── vector.py     # persistent JSON vector index + exact cosine search
├── eval.py       # Recall@K, Precision, MRR, NDCG evaluation
├── identity.py   # stable okf_id migration/resolution
├── memory.py     # temporal memory + review
├── tool.py       # manifest/context/duplicate-check tool surface
├── doctor.py     # manifest/bundle/conformance/index health checks
├── agent.py      # Cursor/Claude/Codex project config
├── dashboard.py  # read-only web dashboard + JSON API
└── mcp.py        # stdio JSON-RPC MCP server
```

The package is typed (PEP 561) and follows okflint's deterministic-first
philosophy: no LLM in the engine.

---

## Performance

`okfoo bench` measures scan, render, validate, vector indexing and search. On
the self-bundle (90 concepts): render ~2.0 s, validate ~0.6 s cold / ~0.4 s
cached, BM25 search ~0.7 s cold / ~0.5 s cached. `sync --jobs N` parallelises
file work, and content-keyed caches make repeated runs cheaper. See
[`docs/PERFORMANCE.md`](docs/PERFORMANCE.md) for methodology and the HNSW
decision.

## This repository's own bundle

okfoo dogfoods itself. `okf-base.yaml` and `.okf/knowledge/` are committed,
and CI enforces both conformance and freshness:

```bash
okfoo validate --strict --manifest okf-base.yaml
okfoo sync --full --quiet && git diff --exit-code -- .okf/knowledge
```

The bundle is regenerated from the tracked source tree; internal state
(`.okf/state.json`, `.okfoo/`) is ignored. Query it with `okfoo search ...`,
`okfoo manifest`, or the MCP server.

## Documentation

- [Documentation site](https://nachoverdon.github.io/okfoo/) — rendered HTML
  version of these guides.
- [`docs/CLI.md`](docs/CLI.md) — full command and flag reference.
- [`docs/API.md`](docs/API.md) — stable library surface.
- [`docs/DEPRECATION.md`](docs/DEPRECATION.md) — deprecation windows and mechanics.
- [`docs/UPGRADING.md`](docs/UPGRADING.md) — supported upgrade path and 1.0 notes.
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — module map and data flow.
- [`docs/PERFORMANCE.md`](docs/PERFORMANCE.md) — benchmarks, caches and tuning.
- [`docs/SCALING.md`](docs/SCALING.md) — measured scale envelope and decisions.
- [`docs/ROADMAP.md`](docs/ROADMAP.md) — Stage 4/5/6 plan and client matrix.
- [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md) — MCP, dashboard and Docker.
- [`docs/RELEASING.md`](docs/RELEASING.md) — PyPI trusted publishing and tags.
- [`docs/PORTING.md`](docs/PORTING.md) — Python vs. Go decision and parity.
- [`docs/PLUGINS.md`](docs/PLUGINS.md) — importers, embedders and MCP tools.
- [`docs/COMPATIBILITY.md`](docs/COMPATIBILITY.md) — MCP client matrix.
- [`CHANGELOG.md`](CHANGELOG.md) · [`CONTRIBUTING.md`](CONTRIBUTING.md)
- [`ATTRIBUTION.md`](ATTRIBUTION.md) — upstream licensing and lineage.
- [`SECURITY.md`](SECURITY.md) — vulnerability reporting and security posture.

## Development

```bash
uv sync --all-extras
uv run pytest            # 500+ tests (unit + adapted okflint suite)
uv run ruff check src tests
uv run mypy src
```

The adapted upstream suite in `tests/upstream/` pins the v0.3 validator
semantics against okflint's original tests.

## License

MIT. Upstream notices and lineages are in [`ATTRIBUTION.md`](ATTRIBUTION.md).

`okfoo` merges two upstream projects for the latest **Open Knowledge Format
(OKF) v0.3**:

- [`superops-team/okf`](https://github.com/superops-team/okf) — generation,
  document import, hybrid search, MCP, identity and temporal memory.
- [`okflint`](https://github.com/bramtenhove/okflint/tree/feat/okf-0.3)
  (fork of [`mattdav/okflint`](https://github.com/mattdav/okflint)) — the
  v0.3 validator, audit and `index.md` generator.

The validator core is reused from okflint (MIT, credited in
[`ATTRIBUTION.md`](ATTRIBUTION.md)); the generator/search side is a Python port
of okf's Go implementation.

> The detailed porting decision (why Python rather than Go) is recorded in
> [`docs/PORTING.md`](docs/PORTING.md).
```
