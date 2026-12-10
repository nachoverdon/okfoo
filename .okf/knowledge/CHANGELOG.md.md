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
  at: '2026-12-10T16:56:28+00:00'
sources:
- id: source
  resource: /CHANGELOG.md
  title: CHANGELOG.md
  last_modified: '2026-12-10T16:56:28+00:00'
x-okfoo-source-hash: aecc2c3d98359c873aa38b69e8b80b541c096f1c9069afa26ecb2573ca9bb785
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
| Bytes | 13167 |
| Lines | 285 |

## Content

Excerpt of `CHANGELOG.md` (captured at generation).

```markdown
# Changelog

All notable changes to `okfoo` are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/), and the project adheres to
semantic versioning.

## [Unreleased]

### Changed

- **CI hardening** — the quality job now runs branch coverage with an 85%
  floor and 90% changed-line coverage, builds/installs the wheel in a clean
  venv, and runs `actionlint`, `zizmor` and `pip-audit`. Platform tests run in a
  separate matrix; Docker builds on relevant pull requests; nightly benchmarks
  enforce `benchmarks/budgets.json`; actions are pinned to commit SHAs.
- **Coverage** — statement coverage is 88.5% and branch coverage 85.8%, up from
  84.3% branch coverage.

## [1.1.0] — 2026-12-10

Sync now respects repository ignore rules, filter patterns are configurable,
binary artifacts are skipped by content, and agent skill files are discoverable.

### Added

- **Sync filters** — repeatable `--exclude` and `--include` flags, plus
  `--no-gitignore`; `base.roots[].exclude_patterns` from `okf-base.yaml` also
  filters sync. Path excludes now match descendants without a trailing `/**`.
- **Verbose skips** — `okfoo sync --verbose` and `okfoo watch --verbose` list
  skipped paths.
- **Antigravity skill** — `agent apply --client antigravity` writes
  `.agents/skills/okfoo/SKILL.md` alongside the MCP config.
- **Agent Skills frontmatter** — generated Claude/Antigravity skill files and
  the MCP `skill://` resource start with `name`/`description` YAML frontmatter.

### Changed

- **Gitignore by default** — in Git work trees, `sync` lists tracked files and
  untracked files allowed by `.gitignore`; ignored untracked files are no
  longer mirrored. Use `--no-gitignore` to opt out.
- **Binary detection** — files with a NUL byte in the first 8 KiB are skipped
  even when their extension is unknown (fixes binary `.slp`, `.gct`, `.log`
  artifacts polluting the bundle).

### Fixed

- Binary, ignore and skill-discovery issues reported as #8, #9 and #10.

## [1.0.0] — 2026-12-10

Stable release: the public API is frozen, quality budgets are enforced, and
Linux, macOS and Windows are supported.

### Added

- **Public API contract** — `docs/API.md`, `docs/DEPRECATION.md` and
  `tests/data/public_api.json` freeze stable names and plugin API version `1`.
- **Property-based tests** — Hypothesis checks timestamp parsing, slug safety,
  actor parsing and concept round-trips.
- **Performance budgets** — `okfoo bench --budget FILE` plus
  `benchmarks/budgets.json`; CI fails on order-of-magnitude regressions.
- **Cross-platform CI** — Linux (3.12/3.13), macOS and Windows (3.12), with
  LF-normalized checkouts.
- **Documentation audit** — tests check local links, mkdocs navigation and CLI
  command coverage.
- **Upgrade and release policy** — `docs/UPGRADING.md` and a support/cadence
  section in `docs/RELEASING.md`.

### Changed

- **Coverage gate** — CI requires 85% statement coverage.
- **Unsupported versions** — `SECURITY.md` now names the 0.6.x line.

### Fixed

- **Slug truncation** — `slugify` no longer leaves a trailing hyphen when a
  long input is cut at 64 characters.

## [0.6.1] — 2026-12-10

### Fixed

- **Docs deployment** — the `Docs` workflow deploys on pushes to `master`
  (including the release commit) instead of `v*` tags, which the GitHub Pages
  environment does not allow. The site now reflects the current release.

## [0.6.0] — 2026-12-10

Documentation-aware code extraction is complete: large source files can now
produce one `API` concept per public symbol.

### Added

- **Per-symbol `API` concepts** — `okfoo sync --api-concepts` (also on
  `watch`) emits one concept per public symbol for files at or above
  `--api-min-lines` (default 400), capped by `--api-max-per-file` (default
  20). Concepts include the matched docstring/JSDoc/Javadoc/GoDoc/Rustdoc
  text, a bounded source snippet, `resource: /path#symbol`, and
  `x-okfoo-api-source` / `x-okfoo-api-symbol` provenance.
- **Safe lifecycle** — API concepts are tracked in `.okf/state.json` and
  pruned when a symbol disappears, a file drops below the threshold, or API
  generation is turned off.
- **Manifest support** — `okfoo init` and the dogfood manifest declare the
  `API` type and its optional fields.

### Changed

- **Docs site freshness** — the roadmap and index pages now track the current
  release, per-symbol API concepts and the client matrix.

## [0.5.0] — 2026-12-10

Operational hardening: more clients, HTTP transport, multi-bundle serving and
release/supply-chain operations.

### Added

- **MCP client matrix** — agent config adapters for Antigravity
  (`.agents/mcp_config.json`) and OpenCode (`opencode.json`), plus a
  `docs/COMPATIBILITY.md` matrix for Cursor, Claude Code, Codex, Antigravity
  and OpenCode.
- **MCP HTTP transport** — `okfoo mcp --http` with JSON/SSE responses, bearer
  tokens, origin checks, a `/health` endpoint and a loopback-by-default bind.
- **Multi-bundle MCP** — repeatable `--bundle [NAME=]DIR`; tools accept an
  optional `bundle` argument and default to the first bundle.
- **Operational hardening** — dashboard `/health` and Prometheus `/metrics`,
  Docker `HEALTHCHECK`, SPDX SBOM workflow, Dependabot, and `SECURITY.md`.

## [0.4.0] — 2026-12-10

### Added

- **ONNX semantic backend** — `okfoo[onnx]` uses ONNX Runtime + tokenizers
  with a cached MiniLM model (`OKFOO_ONNX_CACHE`); `--embedder onnx` works for
  vector, search and eval. `auto` prefers ONNX, then sentence-transformers,
  then the hashing fallback.
- **Semantic golden set and weekly gate** — `benchmarks/golden_semantic.json`
  and a weekly `Semantic` workflow with recorded Recall@K/MRR/NDCG thresholds.
- **Documentation-aware extraction** — Python docstrings, GoDoc, JSDoc,
  Javadoc/KDoc and Rustdoc comments are embedded in generated concepts under
  `## API Documentation` (fenced so example links are not validated as real
  links).
- **MOBI/AZW/AZW3 import** — optional path through Calibre's external
  `ebook-convert`; no unmaintained or license-unclear parser is bundled.
- **IPYNB import** — Jupyter notebooks become Markdown with code cells in
  fenced blocks.
- **EPUB import** — spine XHTML is extracted with the standard library
  (`zipfile` + XML), no extra dependency.
- **URL import** — `okfoo add --url` with SSRF protections (private/loopback
  blocked by default), validated redirects, size/time limits and URL
  provenance.
- **Scale harness** — `scripts/scale-bench.sh` and `docs/SCALING.md` with
  measured results on 90, 208 and 5,000-concept trees, plus the HNSW decision.
- **Plugin API** — `okfoo.plugins` entry points for importers, embedders and
  MCP tools, with isolated failures reported by `doctor` and an example
  AsciiDoc plugin.
- **Docker image and deployment guide** — multi-stage `Dockerfile`,
  `.dockerignore`, a Docker CI build, and `docs/DEPLOYMENT.md` for stdio MCP,
  dashboard and containers.
- **Doctor extras/cache checks** — reports available optional backends and
  whether the ONNX model is cached.

### Fixed

- `sync --output` to an absolute path outside the repository no longer
  crashes; state records absolute concept paths when needed.

## [0.3.0] — 2026-12-10

### Added

- **Documentation site** — MkDocs Material site deployed to GitHub Pages from
  `docs/`, with a rendered index and navigation.
- **MCP prompts** — `okfoo-query` and `okfoo-workflow`, exposed via
  `prompts/list` and `prompts/get`, alongside the existing tools and skill
  resource.
- **Modern MCP era** — stateless `2026-07-28` requests with per-request
  `_meta`, `server/discover`, the modern tool subset, the static Skill
  resource, and `skills/list`/`skills/get` behind the Skills extension
  capability. The legacy `2024-11-05` era is retained, with explicit mixed-era
  rejection.

## [0.2.0] — 2026-12-10

Performance and retrieval-quality hardening.

### Added

- **Benchmark harness (`bench.py`)** — `okfoo bench` measures scan, render,
  validate, vector indexing and search with wall time and peak allocation.
- **Parallel generation** — `okfoo sync --jobs N` and `okfoo watch --jobs N`
  for larger working trees.
- **Validation cache (`cache.py`)** — content-keyed whole-run diagnostics
  (`.okfoo/validation-cache.json`); `validate --no-cache` bypasses it.
- **BM25 cache** — persistent content-keyed lexical index
  (`.okf/knowledge/.okfoo/bm25.json`); `search --no-cache` bypasses it.
- **Grouped evaluation** — source recall, group NDCG, diversity and occupancy
  (`okfoo eval --group-by concept|source|folder`).
- **Retrieval gates** — `--min-recall`, `--min-mrr`, `--min-ndcg` and
  `--min-src-recall` exit 1 below a threshold.
- **Golden set and CI gates** — `benchmarks/golden_self.json`, a lexical gate
  on every push, and a nightly lexical+hybrid gate with a benchmark artifact.
- **Performance docs** — `docs/PERFORMANCE.md` with baselines, cache effects,
  tuning and the exact-scan/HNSW decision.

### Changed

- BM25 tokenization filters English stop-words, improving natural-language
  queries.
- Generated concepts embed larger source excerpts (500 lines / 20k chars) and
  include full Markdown documents (up to 200k chars), so later sections are
  searchable.
- `okfoo eval` deduplicates chunk hits by concept before scoring, fixing
  recall values above 1.0.

### Notes

- The exact vector scan remains the default. HNSW is deferred until the
  benchmark shows a need; see `docs/PERFORMANCE.md`.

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
  validation hooks, and best-effort symbol extraction (Python AST +
  Go/Rust/JS/TS/Java regexes).
- **Watcher (`watch.py`)** — dependency-free polling sync (`--once` for CI).
- **Durable capture (`capture.py`)** — idempotent, size-limited note, feedback
  and dated log writes; exposed through both the CLI and MCP.
- **Importer (`importer.py`)** — PDF, DOCX, XLSX, PPTX, HTML, CSV, TXT and
  Markdown, with heading-aware derived chunks.
- **Search (`search.py`)** — BM25 with identifier/CJK tokenization, optional
  semantic search, weighted RRF fusion and grouping.
- **Vector index (`vector.py`, `embeddings.py`)** — persistent JSON index with
  exact cosine search, content-hash incremental rebuilds, MiniLM when
  installed, and a deterministic hashing fallback.
- **Evaluation (`eval.py`)** — Recall@K, Precision, MRR and NDCG against a
  golden query set, with strategy comparison.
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
  `manifest`, `context`, `graph`, `export`, `vector`, `eval`, `mcp`,
  `dashboard`, `agent`, `hook`, `identity`, `memory`, `note`, `feedback`,
  `log` and `watch`. `validate --strict` promotes warnings to failure.
- **Documentation** — `docs/CLI.md`, `docs/ARCHITECTURE.md`,
  `docs/PORTING.md`, `CHANGELOG.md`, `CONTRIBUTING.md` and `uv.lock`.
- **Tests** — 500+ tests, including the adapted okflint suite that pins v0.3
  validator semantics.
- **Packaging/CI** — hatchling build, PEP 561 marker, GitHub Actions (CI and
  release via PyPI trusted publishing), pre-commit, and compliance artifacts
  (`NOTICE`, `LICENSES/` with Apache-2.0 and okflint MIT).

### Notes

- The Go implementation's HNSW index and native ONNX asset pipeline were
  deliberately replaced by an exact JSON vector scan and optional
  `sentence-transformers`, keeping the package pure-Python and deterministic.
- Upstream licensing and lineage are recorded in `ATTRIBUTION.md`.
```
