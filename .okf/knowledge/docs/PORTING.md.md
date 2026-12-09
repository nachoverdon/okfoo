---
type: Document
title: PORTING.md
description: Document file docs/PORTING.md (markdown).
resource: /docs/PORTING.md
tags:
- markdown
- document
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /docs/PORTING.md
  title: docs/PORTING.md
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: febcb337959d2d078416d2a5e465fe18eac1ab960e6deee8e92d5b59ddd94647
okf_id: okf_9501527bf1f2081c5158daf285c5d19d
---

# Overview

Auto-generated concept for `docs/PORTING.md`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Document |
| Language | markdown |
| Path | `docs/PORTING.md` |
| Bytes | 4000 |
| Lines | 82 |

## Content

Excerpt of `docs/PORTING.md` (captured at generation).

```markdown
# Porting decision: Python vs. Go

This document records the analysis requested before implementation: should
`okfoo` port `superops-team/okf` from Go to Python, or become a Go project and
port `okflint` to Go?

## Inventory

| | `superops-team/okf` | `okflint` (fork) |
| --- | --- | --- |
| Language | Go 1.26 | Python ≥3.12 |
| Source size | ~30,100 LOC | ~4,300 LOC |
| Test size | ~31,800 LOC | ~6,000 LOC |
| Spec | v0.2 | v0.1 / v0.2 / **v0.3** |
| Role | generator, search, MCP, memory | validator, audit, index |
| Dependencies | `pure-onnx`, `coder/hnsw`, `downmark`, `excelize`, `pdf`, `fsnotify`, `yaml.v3` | `pyyaml`, `beartype` |
| Native assets | ~40 MB per OS/arch embedded via `go:embed`, `dlopen`/purego, `fetch-*.sh` | none |

## Why Python

1. **The spec-correctness core already exists in Python.** okflint's 4,300 LOC
   encode the v0.3 conformance rules (F001–S210), three-stage severities,
   timestamp edge cases, dot-paths, reserved files, actor schemes and extension
   keys. Porting it to Go would throw away ~6,000 LOC of tests that pin the
   spec's corner cases. Reusing it is the lowest-risk path.
2. **Go's hard parts become thin Python bindings.** okf hand-rolled ONNX
   embeddings, HNSW, document conversion and MCP precisely because Go's
   ecosystem is weak there. In Python those are mature wheels:
   `onnxruntime`/`sentence-transformers`, `hnswlib`/`faiss`, `pypdf`/
   `python-docx`/`openpyxl`/`python-pptx`, and the official `mcp` SDK. The
   ~8–10k LOC of platform-specific Go engineering largely disappears.
3. **v0.2-only logic had to be redesigned anyway.** okf targets v0.2; the merge
   target is v0.3, so its lint and parts of its parser were never going to port
   verbatim.
4. **Workload is I/O-bound.** Scanning a repository and running a linter is
   dominated by filesystem I/O; retrieval heavy lifting lives in C/Rust wheels.
   Python orchestration is adequate.

## Why not Go

- Porting okflint to Go re-derives v0.3 semantics *and* loses its test suite.
- Go would retain okf's native-asset pipeline (per-platform ONNX libraries,
  `dlopen`, extraction cache) — real maintenance cost for little gain.
- The only clear Go advantage is single-binary distribution. `uv`/`pipx`
  covers the CLI use case, and a standalone build can be added later.

## Decision

Build `okfoo` in Python. Port okf's generation/search/MCP/memory features to
Python and reuse okflint's v0.3 validator, audit and index modules (MIT,
attributed) as the correctness core.

## Reuse and licensing

- okf features were **ported** (reimplemented), not copied line-for-line.
- okflint modules (`scanner`, `manifest`, `validate`, `audit`, `cohesion`,
  `index`, `vault`) were **adapted** with the package rename and retain their
  MIT license; see `ATTRIBUTION.md`.

## Parity status

| okf feature | okfoo status |
| --- | --- |
| Git scan + incremental sync + hook | Ported (`generate.py`) |
| Working-tree watch | Ported as polling (`watch.py`) |
| Document import + derived chunks | Ported (`importer.py`) |
| Durable note/log/feedback capture | Ported (`capture.py`, MCP tools) |
| Lexical + semantic + RRF search | Ported (`search.py`) |
| Persistent vector index | Ported, JSON/exact-scan, hash-incremental (`vector.py`) |
| Eval (Recall/Precision/MRR/NDCG) | Ported (`eval.py`) |
| Stable identity | Ported (`identity.py`) |
| Temporal memory + review | Ported (`memory.py`) |
| MCP tool server | Ported, read + bounded capture (`mcp.py`) |
| Agent config (Cursor/Claude/Codex) | Ported (`agent.py`) |
| Dashboard | Ported, read-only (`dashboard.py`) |
| Tool manifest/context/memory-check | Ported (`tool.py`) |
| Health checks | Added (`doctor.py`) |
| Graph/export | Added (`graph`, `export`) |
| HNSW approximate index | Deliberately replaced by exact scan (deterministic, no C extension) |
| Native ONNX asset pipeline | Replaced by optional `sentence-transformers` / hash fallback |
| Go-only eval traps / stress harness | Not ported (Go-specific) |
```
