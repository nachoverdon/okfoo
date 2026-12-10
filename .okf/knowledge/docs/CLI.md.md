---
type: Document
title: CLI.md
description: Document file docs/CLI.md (markdown).
resource: /docs/CLI.md
tags:
- markdown
- document
generated:
  by: okfoo/scanner
  at: '2026-12-10T14:52:59+00:00'
sources:
- id: source
  resource: /docs/CLI.md
  title: docs/CLI.md
  last_modified: '2026-12-10T14:52:59+00:00'
x-okfoo-source-hash: 5a029eafd056a8cca27063c93bfc35a9cc095a685008345e9d7de436960e12af
okf_id: okf_c1633635de02f84bb7e59abd93f7fa4d
---

# Overview

Auto-generated concept for `docs/CLI.md`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Document |
| Language | markdown |
| Path | `docs/CLI.md` |
| Bytes | 15939 |
| Lines | 465 |

## Content

Excerpt of `docs/CLI.md` (captured at generation).

```markdown
# CLI reference

`okfoo --help` lists every command. Global: `--version`.

All commands that read a bundle accept `--bundle` (default
`.okf/knowledge`). Most commands that touch the repository accept `--repo`
(default `.`). Relative paths resolve against the current directory.

---

## Setup

### `okfoo init`

Create `.okf/knowledge`, a v0.3 `okf-base.yaml` and a root `index.md`.

| Option | Description |
| --- | --- |
| `--dir DIR` | Target repository (default `.`). |
| `--force` | Overwrite an existing manifest. |

```bash
okfoo init
```

### `okfoo sync` / `okfoo scan`

Generate or update concepts from the Git tree.

| Option | Description |
| --- | --- |
| `--repo DIR` | Repository (default `.`). |
| `--output DIR` | Bundle output (default `.okf/knowledge`). |
| `--full` | Ignore incremental state and rescan everything. |
| `--dry-run` | Report changes without writing. |
| `--quiet` | Suppress the summary. |
| `--max-files N` | Cap emitted files (default 5000). |
| `--max-bytes N` | Per-file size cap (default 1,000,000). |
| `--exclude PATTERN` | Additional exclude pattern (repeatable). |
| `--include PATTERN` | Force-include a path/glob, even if ignored (repeatable). |
| `--no-gitignore` | Scan ignored untracked files too. |
| `--verbose` | List skipped paths (including skipped binaries). |
| `--jobs N` | Worker threads (0 = CPU count; 1 = sequential). |
| `--api-concepts` | Also emit per-symbol `API` concepts for large source files. |
| `--api-min-lines N` | Minimum source lines for API concepts (default 400). |
| `--api-max-per-file N` | Maximum API concepts per source file (default 20). |
| `--state FILE` | Incremental state file (default `.okf/state.json`). |

In Git work trees, `sync` lists tracked files plus untracked files allowed by
`.gitignore`; ignored untracked files are not mirrored. Patterns from
`base.roots[].exclude_patterns` in `okf-base.yaml` are added to the excludes.
`--exclude` adds patterns (bare names, paths and globs such as `*.tmp` or
`vendor/**`); `--include` overrides both gitignore and excludes for an explicit
path or glob. `--no-gitignore` scans ignored untracked files (full filesystem
walk). Files whose first 8 KiB contain a NUL byte are treated as binary and
skipped; `--verbose` lists them (and every other skipped path).

Files at or above `--api-min-lines` additionally get one concept per public
symbol when `--api-concepts` is set:

```bash
okfoo sync --api-concepts
okfoo sync --api-concepts --api-min-lines 200 --api-max-per-file 40
```

API concepts carry `type: API`, `resource: /path#symbol`, the matched
docstring/JSDoc/Javadoc/GoDoc/Rustdoc text, a bounded source snippet, and
`x-okfoo-api-source` / `x-okfoo-api-symbol` provenance. They live under
`api/` in the bundle, use `generated.by: okfoo/scanner`, and are pruned when a
symbol disappears, a file drops below the threshold, or a later sync runs
without `--api-concepts`. Private (`_`-prefixed) Python names are skipped.
The `API` type must be declared in the manifest; `okfoo init` writes it.

### `okfoo watch`

Poll the working tree and sync on change.

| Option | Description |
| --- | --- |
| `--repo DIR` | Repository (default `.`). |
| `--output DIR` | Bundle output. |
| `--interval SEC` | Poll interval (default 1.0). |
| `--once` | Run a single cycle and exit (CI-friendly). |
| `--quiet` | Suppress per-cycle output. |
| `--exclude PATTERN` | Additional exclude pattern (repeatable). |
| `--include PATTERN` | Force-include a path/glob (repeatable). |
| `--no-gitignore` | Scan ignored untracked files too. |
| `--verbose` | List skipped paths. |
| `--jobs N` | Worker threads (0 = CPU count). |
| `--api-concepts` | Also emit per-symbol `API` concepts. |
| `--api-min-lines N` | Minimum source lines for API concepts. |
| `--api-max-per-file N` | Maximum API concepts per source file. |

### `okfoo add FILES...`

Import PDF, DOCX, XLSX, PPTX, HTML, CSV, TXT, Markdown, EPUB, IPYNB, MOBI, AZW or AZW3.

| Option | Description |
| --- | --- |
| `--url URL` | Import an http(s) URL (repeatable). |
| `--allow-private` | Permit private/loopback URL targets for trusted networks. |
| `--repo DIR` | Repository root for bundle-relative paths. |
| `--output DIR` | Bundle output. |
| `--dry-run` | Convert and report without writing. |

URL imports validate the scheme/host, block private, loopback, link-local and
reserved addresses by default (SSRF protection), follow at most five validated
redirects, and enforce a 32 MiB size cap and 30 s timeout. The original URL is
recorded in `sources`.

Requires `okfoo[docs]` for PDF/DOCX/XLSX/PPTX/HTML (HTML has a plain-text
fallback). MOBI/AZW/AZW3 require Calibre's `ebook-convert` on `PATH`; Calibre
is an optional external GPL-3.0 tool and is not bundled or linked. Long
documents also emit `__cN` derived chunk concepts.

### `okfoo prune`

Remove generated concepts whose source file disappeared. Only files with
`generated.by: okfoo/*` are candidates.

| Option | Description |
| --- | --- |
| `--repo DIR` | Repository root. |
| `--output DIR` | Bundle output. |
| `--dry-run` | List without deleting. |

### `okfoo hook`

Install or remove a Git hook.

| Option | Description |
| --- | --- |
| `--repo DIR` | Repository root. |
| `--type post-commit\|pre-commit` | `post-commit` syncs; `pre-commit` validates. |
| `--uninstall` | Remove an okfoo-owned hook. |

---

## Validation and audit

### `okfoo validate` (alias `lint`)

Normative v0.3 conformance gate. Exit 0 if conformant, 1 otherwise, 2 on
manifest/configuration error.

| Option | Description |
| --- | --- |
| `--manifest FILE` | Manifest (default `okf-base.yaml`). |
| `--vault FILE` | `okf-vault.json` for multi-bundle mode. |
| `--json` | Machine-readable diagnostics. |
| `--strict` | Treat warnings as failure. |
| `--no-cache` | Bypass the validation result cache. |
| `TARGETS...` | Files or directories (default: manifest roots). |

```bash
okfoo validate --manifest okf-base.yaml
okfoo validate --strict --json
```

### `okfoo validate-manifest FILE`

Validate a manifest's structure alone, without scanning a base. Exit 0 valid,
2 invalid. `--json` for machine output.

### `okfoo audit`

Descriptive inventory (statistics, broken links, split candidates). Always
exits 0.

| Option | Description |
| --- | --- |
| `--manifest FILE` | Manifest to audit. |
| `--bundle DIR` | Single bundle root. |
| `--vault FILE` | `okf-vault.json` for multi-bundle mode. |
| `--apply` | Write a dated JSON report to `.okfoo/`. |

### `okfoo index`

Generate OKF §8 `index.md` files. Dry-run (diff) by default.

| Option | Description |
| --- | --- |
| `--manifest FILE` | Manifest. |
| `--vault FILE` | Multi-bundle mode. |
| `--apply` | Write changed indexes. |

---

## Search and vectors

### `okfoo search QUERY`

| Option | Description |
| --- | --- |
| `-k, --top-k N` | Number of hits (default 10). |
| `--semantic` | Enable the semantic channel. |
| `--lexical-weight F` | RRF weight for lexical (default 0.5). |
| `--vector FILE` | Vector index path. |
| `--embedder auto\|onnx\|minilm\|hash` | Embedder selection. |
| `--no-cache` | Bypass the persistent BM25 cache. |
| `--group-by concept\|source\|folder` | Group results. |
| `--json` | JSON output. |

Without `--semantic`, search is BM25-only. With a persisted index, semantic
search fuses the two channels; otherwise it builds an in-memory index.

### `okfoo vector index|rebuild|status`

| Option | Description |
| --- | --- |
| `--bundle DIR` | Bundle root. |
| `--index FILE` | Index path (default `<bundle>/.okfoo/vector.json`). |
| `--embedder auto\|onnx\|minilm\|hash` | Embedder selection. |
| `--incremental` | Reuse vectors for unchanged chunks. |
| `--json` | JSON output (status). |

```bash
okfoo vector index --embedder hash     # offline, deterministic
okfoo vector index --embedder onnx     # MiniLM via ONNX Runtime
okfoo vector index --incremental
okfoo vector status
```

ONNX models are downloaded once and cached under `~/.cache/okfoo/onnx-minilm`
(override with `OKFOO_ONNX_CACHE`).

### `okfoo eval`

Score retrieval against a golden query set.

| Option | Description |
| --- | --- |
| `--golden FILE` | Golden JSON (required). |
| `--bundle DIR` | Bundle root. |
| `--strategies LIST` | `lexical,semantic,hybrid` (default `lexical`). |
| `--compare` | Shortcut for all three strategies. |
| `--vector FILE` | Vector index path. |
| `--embedder auto\|onnx\|minilm\|hash` | Embedder selection. |
| `--group-by concept\|source\|folder` | Evaluate grouped projections. |
| `--min-recall F` / `--min-mrr F` / `--min-ndcg F` | Exit 1 below a threshold. |
| `--min-src-recall F` | Grouped source-recall threshold. |
| `--json` | Full JSON report. |

Golden format:

```json
{"k": 5, "cases": [{"query": "...", "expected_docs": ["path.md"]}]}
```

### `okfoo bench`

Measure scan, render, validate, vector and search performance.

| Option | Description |
| --- | --- |
| `--repo DIR` | Repository root. |
| `--bundle DIR` | Bundle path. |
| `--manifest FILE` | Manifest path. |
| `--runs N` | Repetitions per benchmark (default 3). |
| `--jobs N` | Worker threads for scan/render (0 = CPU count). |
| `--query TEXT` | Query used for the search benchmark. |
| `--budget FILE` | Fail with exit 1 when a benchmark exceeds the JSON budget. |
| `--json` | Machine-readable results. |

```bash
okfoo bench --runs 5
okfoo bench --runs 5 --jobs 1
okfoo bench --runs 1 --budget benchmarks/budgets.json
```

A budget maps benchmark names to `max_median_seconds` and `max_peak_mb`:

```json
{"scan": {"max_median_seconds": 10, "max_peak_mb": 200}}
```

Unknown benchmark names and negative values are rejected. CI runs the
self-bundle budget on Linux/Python 3.12 as a regression guard.

---

## Inspection and export

### `okfoo status`

Concept counts by type and staleness. `--json` for machine output.

### `okfoo doctor`

Health checks: manifest, OKF version, bundle, conformance, Git hook, vector
index, staleness. Exit 1 on any hard failure.

| Option | Description |
| --- | --- |
| `--repo DIR` | Repository root. |
| `--manifest FILE` | Manifest path. |
| `--bundle DIR` | Bundle root. |
| `--index FILE` | Vector index path. |
| `--json` | JSON output. |

### `okfoo manifest`

Metadata-only listing; never reads concept bodies.

| Option | Description |
| --- | --- |
| `--limit N` / `--offset N` | Pagination. |
| `--type LIST` / `--tag LIST` | Filters (within-dimension OR). |
| `--for-path PATH` | Match `code_refs` against a repository path. |
| `--governance LIST` | `constraint,hold,context`. |
| `--mode summary\|hit\|full` | Progressive disclosure. |
| `--max-tokens N` | Token budget. |
| `--stale-refs` | Report unmatched `code_refs`. |
| `--repo DIR` | Repository root for `--stale-refs`. |
| `--json` | JSON output. |

### `okfoo context --refs IDS`

Read concepts by `okf_id`, concept ID or path (comma-separated). `--json` for
structured output. Exit 1 when nothing matches.

### `okfoo graph`

Export the bundle graph.

| Option | Description |
| --- | --- |
| `--format json\|dot\|mermaid` | Output format. |
| `--output FILE` | Write to a file instead of stdout. |

### `okfoo export`

Export concepts.

| Option | Description |
| --- | --- |
| `--format json\|jsonl` | Output format (default `jsonl`). |
| `--output FILE` | Write to a file instead of stdout. |

---

## Capture

### `okfoo note` / `okfoo feedback`

Create a durable `Note` or `Feedback` concept under `notes/` or `feedback/`.
Writes are idempotent and size-limited.

| Option | Description |
| --- | --- |
| `--title TEXT` | Required title (≤256 chars). |
| `--body TEXT` | Required body (≤64 KiB). |
| `--key KEY` | Required idempotency key (`[A-Za-z0-9._:-]{1,128}`). |
| `--tag TAG` | Repeatable tag. |
| `--bundle DIR` | Bundle root. |

### `okfoo log`

Append a dated entry to `log.md`.

| Option | Description |
| --- | --- |
| `--entry TEXT` | Required entry (≤4096 chars). |
| `--key KEY` | Optional idempotency key. |
| `--bundle DIR` | Bundle root. |

---

## Memory, identity and agents

### `okfoo identity ensure|resolve`

| Subcommand | Description |
| --- | --- |
| `ensure [--apply] [--json]` | Assign deterministic `okf_id` values (dry-run by default). |
| `resolve REF [--json]` | Resolve `okf://concept/<id>` or a bare ID to a path. |

### `okfoo memory queue|check|review`

| Subcommand | Description |
| --- | --- |
| `queue` | List proposed memories, confidence-descending. |
| `check --query TEXT [--threshold F]` | Read-only duplicate detection. |
| `review PATH --review-action approve\|decline\|undo [--expected-state S]` | Compare-and-set transition. |

### `okfoo agent plan|apply|status|remove`

Install project-local MCP config for Cursor, Claude Code, Codex, Antigravity
and OpenCode, plus Agent Skills files for Claude Code
(`.claude/skills/okfoo/SKILL.md`) and Antigravity
(`.agents/skills/okfoo/SKILL.md`). Skill files start with YAML frontmatter
(`name`, `description`) for progressive discovery.

| Option | Description |
| --- | --- |
| `--repo DIR` | Repository root. |
| `--client cursor\|claude\|codex\|antigravity\|opencode\|all` | Repeatable; default `all`. |

`plan` is read-only; `apply` is idempotent; conflicts are reported, never
overwritten.

---

## Servers

### `okfoo mcp`

Serve the bundle over MCP on stdio. Two protocol eras are supported; the first
request selects one.

| Option | Description |
| --- | --- |
| `--bundle [NAME=]DIR` | Bundle root; repeatable for multi-bundle serving. |
| `--http` | Serve streamable HTTP at `POST /mcp` instead of stdio. |
| `--host HOST` | Bind address (default `127.0.0.1`). |
| `--port PORT` | HTTP port (default 8766). |
| `--token TOKEN` | Bearer token (or `OKFOO_MCP_TOKEN`). |
| `--allow-origin ORIGIN` | Extra browser origin allowed (repeatable). |
| `--allow-unauthenticated` | Permit non-loopback binds without a token. |

```bash
okfoo mcp                                  # stdio
okfoo mcp --http --port 8766               # local HTTP
okfoo mcp --http --host 0.0.0.0 --token "$OKFOO_MCP_TOKEN"
okfoo mcp --bundle main=.okf/knowledge --bundle docs=docs/.okf/knowledge
```

In multi-bundle mode, tools accept an optional `bundle` argument matching the
configured name (default: the first bundle).

HTTP responses are JSON by default and SSE when the client sends
`Accept: text/event-stream`. Non-loopback binds require a bearer token unless
`--allow-unauthenticated` is explicitly set; browser origins must be local or
listed with `--allow-origin`. `GET /health` is a liveness endpoint.

**Legacy `2024-11-05`:** start with `initialize`, then `tools/list`/`tools/call`,
`resources/list`/`resources/read`, `prompts/list`/`prompts/get`, and `ping`.

**Modern `2026-07-28`:** every request carries `params._meta` with
`io.modelcontextprotocol/protocolVersion`,
`io.modelcontextprotocol/clientCapabilities` and optional
`io.modelcontextprotocol/clientInfo`. Supports `server/discover`, `tools/*`,
`resources/*`, and `skills/list`/`skills/get` (Skills extension). Success
results include `resultType: "complete"` and a serverInfo `_meta`; cacheable
results add `ttlMs`/`cacheScope`. Missing or wrong-version `_meta` returns
`-32602` / `-32022`; missing Skills capability returns `-32021`. Prompts and
`ping` are legacy-only.

Read tools: `okfoo_status`, `okfoo_search`, `okfoo_context`, `okfoo_manifest`,
`okfoo_validate`. Capture tools: `okfoo_note`, `okfoo_feedback`, `okfoo_log`
(bounded, idempotent). A `skill://okfoo/SKILL.md` resource renders the agent
workflow. Legacy prompts: `okfoo-query` (question) and `okfoo-workflow`.

### `okfoo dashboard`

Serve a local read-only web dashboard.

| Option | Description |
| --- | --- |
| `--bundle DIR` | Bundle root. |
| `--host HOST` | Bind address (default `127.0.0.1`). |
| `--port PORT` | Port (default 8765). |

Endpoints: `/`, `/health`, `/metrics`, `/api/status`, `/api/concepts`,
`/api/graph`, `/api/search?q=`. `/metrics` is Prometheus text format.
```
