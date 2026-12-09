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
  at: '2026-12-09T22:34:08+00:00'
sources:
- id: source
  resource: /README.md
  title: README.md
  last_modified: '2026-12-09T22:34:08+00:00'
x-okfoo-source-hash: eee8887304222a9e3ccc22521a7a535d7ba6ed299469eb5fcf9f454d330d34d5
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
| Bytes | 8957 |
| Lines | 230 |

## Content

Excerpt of `README.md` (captured at generation).

```markdown
# okfoo

[![CI](https://github.com/nachoverdon/okfoo/actions/workflows/ci.yml/badge.svg?branch=master)](https://github.com/nachoverdon/okfoo/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/okfoo.svg)](https://pypi.org/project/okfoo/)
[![Python](https://img.shields.io/pypi/pyversions/okfoo.svg)](https://pypi.org/project/okfoo/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**An OKF v0.3 knowledge base for Python: generate it from Git, validate it
deterministically, and search it — locally.**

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
uv pip install 'okfoo[semantic]'   # sentence-transformers semantic search
```

---

## Quick start

```bash
cd /your/repo
okfoo init            # .okf/knowledge + okf-base.yaml (OKF v0.3)
okfoo sync            # generate concepts from the Git tree
okfoo index --apply   # write index.md files
okfoo validate        # conformance gate (exit 0/1)
okfoo search "retry logic"
```

Import real documents:

```bash
okfoo add report.pdf notes.docx data.xlsx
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
okfoo agent apply                  # Cursor + Claude Code + Codex
okfoo dashboard --port 8765        # http://127.0.0.1:8765
```

---

## Commands

| Command | What it does |
| --- | --- |
| `okfoo init` | Create `.okf/knowledge`, a v0.3 `okf-base.yaml`, and a root `index.md`. |
| `okfoo sync` / `okfoo scan` | Generate concepts from the Git tree; incremental by default. |
| `okfoo watch` | Poll the working tree and sync on change (`--once` for CI). |
| `okfoo add <files>` | Import PDF, DOCX, XLSX, PPTX, HTML, CSV, TXT or Markdown. |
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
```
