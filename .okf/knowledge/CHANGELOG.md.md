---
type: Document
title: CHANGELOG.md
description: Document file CHANGELOG.md (markdown).
resource: /CHANGELOG.md
tags:
- markdown
- document
generated:
  by: okfoo/scanner
  at: '2026-12-09T23:36:08+00:00'
sources:
- id: source
  resource: /CHANGELOG.md
  title: CHANGELOG.md
  last_modified: '2026-12-09T23:36:08+00:00'
x-okfoo-source-hash: 67f44e0496965af5beb417bc5240d7e75c25965fa3664d6f8e7282f4b098000e
okf_id: okf_559651fec2156eff813d3f7a0ad51335
---

# Overview

Auto-generated concept for `CHANGELOG.md`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Document |
| Language | markdown |
| Path | `CHANGELOG.md` |
| Bytes | 4415 |
| Lines | 80 |

## Content

Excerpt of `CHANGELOG.md` (captured at generation).

```markdown
# Changelog

All notable changes to `okfoo` are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/), and the project adheres to
semantic versioning.

## [0.1.0] — 2026-12-09

First release: a Python merge of `superops-team/okf` and `okflint` for
**OKF v0.3**.

### Added

- **Spec model (`spec.py`)** — provenance, trust tiers, lifecycle, attested
  computations, actor conventions, RFC 3339 timestamps, path resolution.
- **Parser (`parser.py`)** — round-trip concept parsing that preserves unknown
  keys and key order (v0.3 §4).
- **Validator (`validate.py`, from okflint)** — three-stage conformance:
  OKF core, manifest profile, and opt-in hygiene, including v0.3 dot-path and
  untyped-Markdown rules.
- **Audit / index / vault** — inventory diagnostics, `index.md` generation, and
  multi-bundle vault support.
- **Generator (`generate.py`)** — Git scan, deterministic concept emission,
  incremental state, orphan pruning, post-commit sync and pre-commit
  validation hooks, best-effort symbol extraction (Python AST +
  Go/Rust/JS/TS/Java regexes), source-hash stamping for clone-stable syncs,
  hidden-path skipping, and `--jobs` parallel file work.
- **Watcher (`watch.py`)** — dependency-free polling sync (`--once` for CI).
- **Durable capture (`capture.py`)** — idempotent, size-limited note, feedback
  and dated log writes; exposed through both the CLI and MCP.
- **Importer (`importer.py`)** — PDF, DOCX, XLSX, PPTX, HTML, CSV, TXT and
  Markdown, with heading-aware derived chunks.
- **Search (`search.py`)** — BM25 with identifier/CJK tokenization, English
  stop-word filtering, optional semantic search, weighted RRF fusion, grouping
  and a persistent content-keyed BM25 cache.
- **Validation cache (`cache.py`)** — reuses whole-run diagnostics when the
  manifest and target file metadata are unchanged (`--no-cache` bypasses).
- **Benchmark harness (`bench.py`)** — `okfoo bench` measures scan, render,
  validate, vector and search with wall time and peak allocation.
- **Vector index (`vector.py`, `embeddings.py`)** — persistent JSON index with
  exact cosine search, content-hash incremental rebuilds, MiniLM when
  installed, and a deterministic hashing fallback.
- **Evaluation (`eval.py`)** — Recall@K, Precision, MRR and NDCG against a
  golden query set, strategy comparison, grouped source-recall/NDCG/diversity
  metrics, and `--min-*` CI gates.
- **Identity (`identity.py`)** — deterministic `okf_id` migration and
  `okf://concept/<id>` resolution.
- **Memory (`memory.py`)** — current/all/history views and a
  compare-and-set review workflow.
- **Tool surface (`tool.py`)** — metadata-only manifest, context retrieval,
  `code_refs` matching and duplicate detection.
- **MCP server (`mcp.py`)** — stdio JSON-RPC server with read tools,
  idempotent note/feedback/log capture, and a `skill://okfoo/SKILL.md`
  resource.
- **Graph/export** — `okfoo graph` (JSON/DOT/Mermaid) and `okfoo export`
  (JSON/JSONL).
- **Agent config (`agent.py`)** — project-local Cursor, Claude Code and Codex
  configuration with explicit ownership markers.
- **Dashboard (`dashboard.py`)** — local read-only web UI and JSON API.
- **Unified CLI** with `init`, `sync`/`scan`, `add`, `prune`, `validate`/`lint`,
  `validate-manifest`, `audit`, `index`, `search`, `status`, `doctor`,
  `manifest`, `context`, `graph`, `export`, `vector`, `eval`, `bench`, `mcp`,
  `dashboard`, `agent`, `hook`, `identity`, `memory`, `note`, `feedback`,
  `log` and `watch`. `validate --strict` promotes warnings to failure.
- **Documentation** — `docs/CLI.md`, `docs/ARCHITECTURE.md`,
  `docs/PERFORMANCE.md`, `docs/RELEASING.md`, `docs/PORTING.md`,
  `CHANGELOG.md`, `CONTRIBUTING.md` and `uv.lock`.
- **Tests** — 580+ tests, including the adapted okflint suite that pins v0.3
  validator semantics.
- **Packaging/CI** — hatchling build, PEP 561 marker, GitHub Actions (CI,
  nightly retrieval/benchmark, release via PyPI trusted publishing),
  pre-commit, and compliance artifacts (`NOTICE`, `LICENSES/` with Apache-2.0
  and okflint MIT).

### Notes

- The Go implementation's HNSW index and native ONNX asset pipeline were
  deliberately replaced by an exact JSON vector scan and optional
  `sentence-transformers`, keeping the package pure-Python and deterministic.
- Upstream licensing and lineage are recorded in `ATTRIBUTION.md`.
```
