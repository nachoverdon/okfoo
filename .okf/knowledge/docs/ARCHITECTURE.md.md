---
type: Document
title: ARCHITECTURE.md
description: Document file docs/ARCHITECTURE.md (markdown).
resource: /docs/ARCHITECTURE.md
tags:
- markdown
- document
generated:
  by: okfoo/scanner
  at: '2026-12-10T14:50:57+00:00'
sources:
- id: source
  resource: /docs/ARCHITECTURE.md
  title: docs/ARCHITECTURE.md
  last_modified: '2026-12-10T14:50:57+00:00'
x-okfoo-source-hash: 7e2a47032304ca4e7ef51596f59c6e279cf9c3b0bd3ff3e6e743c4f4bcd8c59b
okf_id: okf_a6aa5f9552f7b0d21eb3108c755253ce
---

# Overview

Auto-generated concept for `docs/ARCHITECTURE.md`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Document |
| Language | markdown |
| Path | `docs/ARCHITECTURE.md` |
| Bytes | 7004 |
| Lines | 135 |

## Content

Excerpt of `docs/ARCHITECTURE.md` (captured at generation).

```markdown
# Architecture

`okfoo` is a Python CLI and library for **OKF v0.3**. It merges the generation,
search and agent surface of `superops-team/okf` (Go) with the validator, audit
and index engine of `okflint` (Python).

## Goals and constraints

- **Deterministic engine.** Parsing, validation, generation, indexing and
  search produce reproducible results. No LLM call sits in the engine.
- **Spec-first.** OKF v0.3 semantics live in `spec.py`; commands and modules
  consume that model rather than re-deriving rules.
- **No data loss.** Parsing and serializing a concept preserves unknown keys
  and key order (v0.3 §4).
- **Pure Python core.** The required install is `beartype` + `PyYAML`. Heavy
  features (document conversion, semantic embeddings) are optional extras.
- **Safe writes.** Generated files are marked, capture is idempotent and
  size-limited, and agent config never overwrites unowned files.

## Module map

| Module | Responsibility |
| --- | --- |
| `spec.py` | v0.3 model: sources, trust tiers, lifecycle, attested computations, actors, timestamps, path resolution. |
| `parser.py` | Concept parse/serialize, round-trip preservation, atomic writes. |
| `scanner.py` | Bundle walk, frontmatter parsing, link extraction (from okflint). |
| `manifest.py` | `okf-base.yaml` loading and self-validation (from okflint). |
| `validate.py` | Three-stage conformance: core, profile, hygiene (from okflint). |
| `audit.py`, `cohesion.py`, `index.py`, `vault.py` | Inventory, cohesion analysis, `index.md` generation, multi-bundle vault (from okflint). |
| `generate.py` | Git scan → concepts, symbols/docs/excerpts, incremental state, prune, hooks. |
| `watch.py` | Polling working-tree watcher. |
| `importer.py` | PDF/DOCX/XLSX/PPTX/HTML/CSV/TXT/MD → Markdown, heading-aware chunks. |
| `capture.py` | Idempotent note/feedback/log writes. |
| `search.py` | BM25, stop-words, optional semantic channel, RRF, grouping, BM25 cache. |
| `cache.py` | Content-keyed validation result cache. |
| `embeddings.py` | MiniLM adapter (optional) + deterministic hashing fallback. |
| `vector.py` | Persistent JSON vector index, exact cosine, hash-incremental rebuilds. |
| `eval.py` | Recall@K, Precision, MRR, NDCG and grouped metrics against golden queries. |
| `bench.py` | Scan/render/validate/vector/search micro-benchmarks. |
| `identity.py` | Deterministic `okf_id` migration and `okf://concept/<id>` resolution. |
| `memory.py` | Temporal current/all/history views and compare-and-set review. |
| `tool.py` | Metadata manifest, context lookup, `code_refs`, duplicate detection. |
| `mcp.py` | Dual-era (legacy/modern) MCP server: tools, resources, prompts, skills. |
| `agent.py` | Project-local Cursor/Claude/Codex configuration. |
| `dashboard.py` | Read-only HTTP UI and JSON API. |
| `doctor.py` | Manifest/bundle/conformance/index health checks. |
| `cli.py` | Unified command dispatcher. |

## Data flow

```
Git working tree
      │  sync / watch
      ▼
generate.py ──► .okf/knowledge/*.md  ◄── importer.py (add)
      │                    │
      │                    ├──► scanner.py ──► validate.py ──► diagnostics
      │                    ├──► parser.py  ──► spec.Concept
      │                    ├──► search.py  ──► BM25 + semantic + RRF
      │                    ├──► vector.py  ──► .okfoo/vector.json
      │                    └──► dashboard.py / mcp.py / tool.py
      ▼
okf-base.yaml (manifest) ──► validator profile
```

### Generation

1. `git diff` (or `ls-files`) selects candidates; in Git work trees a full scan
   also uses `git ls-files` so `.gitignore` is respected, with `--no-gitignore`
   as an escape hatch. Explicit `--include` paths override ignore/exclude
   rules.
2. Files are classified by extension, filtered (dot-paths, binaries, excludes,
   size caps) and rendered as concepts with metadata, symbols, extracted doc
   comments and a bounded excerpt. Content sniffing (NUL byte in the first
   8 KiB) skips binary files with custom extensions.
3. `--api-concepts` adds one `API` concept per public symbol for source files
   at or above `--api-min-lines`, carrying the matched doc comment, a source
   snippet and provenance back to the file.
4. State in `.okf/state.json` enables incremental updates and safe pruning of
   `generated.by: okfoo/*` files only, including stale per-symbol concepts.

### Validation

1. `validate.py` resolves the manifest version and selects v0.1/v0.2/v0.3 rules.
2. **Core** rules are hardcoded; **profile** rules come from the manifest;
   **hygiene** rules are opt-in with configurable severity.
3. Exit code: 0 conformant, 1 non-conformant, 2 manifest/configuration error.
   `--strict` promotes warnings to failure.

### Retrieval

1. Concepts are chunked on headings (code fences and tables kept intact).
2. BM25 scores chunks; the optional semantic channel embeds them.
3. Weighted RRF fuses the channels; results dedupe by concept and can be
   grouped by concept/source/folder.
4. `vector index --incremental` reuses vectors for unchanged content hashes.

## Key decisions

- **Reuse over rewrite (validator).** okflint's 4.3k LOC of v0.3 semantics and
  its upstream test suite are adapted rather than reimplemented in Go.
- **Exact vector scan instead of HNSW.** Deterministic, dependency-free, and
  fast enough for typical bundles; no C extension to build.
- **Optional ML.** `sentence-transformers` is an extra; without it, a hashing
  embedder keeps the pipeline testable and functional offline.
- **Bounded MCP writes.** Capture tools accept no paths, require idempotency
  keys, and enforce size/slug limits.
- **Explicit ownership markers.** Agent config uses `agentconfig-v1` markers
  (`x-okfoo-managed` in JSON, comment blocks in TOML/Markdown) and reports
  conflicts instead of overwriting.

## Extension points

- **Embedders** implement the `Embedder` protocol (`name`, `dimension`,
  `embed_query`, `embed_documents`).
- **Importers** register a converter in `importer._CONVERTERS`.
- **MCP tools** add a `Tool` schema and a handler in `mcp._HANDLERS`.
- **Hygiene rules** live in the adapted validator and are configured in the
  manifest.

## Performance

- `scan`/`generate` accept `--jobs` (threads) for large working trees.
- `validate` reuses a content-keyed whole-run cache (`.okfoo/validation-cache.json`).
- `search` reuses a content-keyed BM25 cache (`.okf/knowledge/.okfoo/bm25.json`).
- `vector index --incremental` reuses vectors for unchanged chunks.
- `okfoo bench` measures the pipeline; see `docs/PERFORMANCE.md` for the
  baseline and the exact-scan/HNSW decision.

## Testing

- `tests/` covers spec, parser, generation, import, capture, search, vector,
  eval, identity, memory, tool, MCP, agent, dashboard, doctor, watch and CLI.
- `tests/upstream/` is the adapted okflint suite, pinning v0.3 semantics.
- CI runs ruff, mypy and pytest on Python 3.12 and 3.13.
```
