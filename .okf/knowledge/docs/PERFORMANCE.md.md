---
type: Document
title: PERFORMANCE.md
description: Document file docs/PERFORMANCE.md (markdown).
resource: /docs/PERFORMANCE.md
tags:
- markdown
- document
generated:
  by: okfoo/scanner
  at: '2026-12-09T23:40:44+00:00'
sources:
- id: source
  resource: /docs/PERFORMANCE.md
  title: docs/PERFORMANCE.md
  last_modified: '2026-12-09T23:40:44+00:00'
x-okfoo-source-hash: 97646ca64ee4465716a50d2ca88a9f267ad9c29796de471fe9c612b29b69ffd2
---

# Overview

Auto-generated concept for `docs/PERFORMANCE.md`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Document |
| Language | markdown |
| Path | `docs/PERFORMANCE.md` |
| Bytes | 4702 |
| Lines | 110 |

## Content

Excerpt of `docs/PERFORMANCE.md` (captured at generation).

```markdown
# Performance

This page records the Stage 2 baseline for `okfoo` on its own repository and
explains how to reproduce and tune it.

## Methodology

```bash
okfoo sync --full            # make the self-bundle current
okfoo bench --runs 5         # scan / render / validate / vector / search
okfoo bench --runs 5 --jobs 1
```

- **`okfoo bench`** measures wall-clock time (median and minimum over N runs)
  and Python peak allocation via `tracemalloc` (not RSS).
- `sync (render)` runs generation with `dry_run=True`, so it measures scanning,
  symbol extraction and concept rendering without writing files.
- `validate` uses the cold path; the validation result cache is measured
  separately below.
- `search (BM25)` builds the lexical index and runs one query; the warm cache
  is measured separately below.
- Numbers are machine-specific. Treat them as relative baselines, not
  absolute guarantees.

## Baseline — self-bundle (v0.1.0)

- 83 concepts, 1.8 MB bundle, including full Markdown documents and bounded
  source excerpts.
- Python 3.12, Linux x86_64.

| Operation | Median | Min | Peak MB |
| --- | ---: | ---: | ---: |
| `scan` (auto jobs) | 0.131 s | 0.126 s | 0.89 |
| `sync (render)` | 1.52 s | 1.49 s | 8.58 |
| `validate` (cold) | 0.67 s | 0.66 s | 0.42 |
| `vector index --embedder hash` | 1.18 s | 1.14 s | 2.58 |
| `search` BM25 (cold) | 0.72 s | 0.70 s | 2.74 |

### Cache effects

| Operation | Cold | Warm cache | Saving |
| --- | ---: | ---: | ---: |
| `validate --strict` | 0.56 s | 0.39 s | ~30% |
| `search "validate bundle"` | 0.63 s | 0.54 s | ~14% |

Caches live under `.okfoo/` (ignored by Git):

- `.okfoo/validation-cache.json` — whole-run diagnostics keyed by manifest
  content and file size/mtime.
- `.okf/knowledge/.okfoo/bm25.json` — token counts and chunk text keyed by
  concept content.
- `.okf/knowledge/.okfoo/vector.json` — embeddings keyed by content hash;
  `vector index --incremental` re-embeds only changed chunks.

## Observations

1. **Rendering dominates `sync`.** The cost is per-file work: reading, symbol
   extraction (Python AST or regex), excerpt capture and YAML serialization.
   `--jobs` does not help at 83 files because thread overhead and the GIL
   outweigh the parallel I/O; it is intended for large, I/O-heavy repositories.
2. **Exact vector scan is fine at this scale.** Hash indexing 83 concepts takes
   ~1.2 s; querying is a linear cosine pass. HNSW would add a dependency and
   approximation for no measured benefit here.
3. **Caches pay off on repeated runs.** Validation and search caches are
   content-keyed, so watch loops, pre-commit and repeated CI runs reuse them.
4. **The bundle is moderate.** 1.8 MB for 83 concepts, including full Markdown
   documents and bounded source excerpts.

## Tuning

- **Large repositories:** use `okfoo sync --jobs N` (defaults to CPU count).
  Start with 4–8; threads help when file reads dominate, not when AST parsing
  dominates.
- **Repeated validation:** leave the cache enabled (default). Use
  `--no-cache` only when debugging cache invalidation.
- **Repeated search:** the BM25 cache is enabled by default; `--no-cache`
  bypasses it.
- **Semantic search:** `vector index --incremental` reuses unchanged vectors.
  `--embedder hash` is offline and deterministic; `minilm` needs the
  `[semantic]` extra.
- **Bundle size:** source excerpts are 500 lines / 20k chars per code file;
  Markdown documents are included in full up to 200k chars. Lower these
  constants in `generate.py` for very large monorepos.

## HNSW decision

**Keep the exact scan for v0.1.x.** Revisit when any of these holds on the
target hardware:

- more than ~5,000 indexed chunks, or
- median search > 100 ms with a warm BM25 cache, or
- vector index build > 10 s for a typical repository.

If HNSW is added, it must preserve deterministic tie-breaks and result
reproducibility (fixed seed, exact scan below a small threshold), mirroring the
upstream okf design. The benchmark harness should be extended with a
`vector-search` case before changing the backend.

## CI gates

- Every push: `okfoo validate --strict`, bundle freshness, and a lexical
  retrieval gate (`Recall@5 ≥ 0.9`, `MRR ≥ 0.9`, `NDCG ≥ 0.85`).
- Nightly: a lexical + hybrid gate (`Recall@5 ≥ 0.85`, `MRR ≥ 0.85`,
  `NDCG ≥ 0.8`), a semantic-pipeline smoke check with the offline hash
  embedder, and `okfoo bench --runs 5` uploaded as an artifact. The lexical
  gate is the quality gate; the hash-semantic check only proves the pipeline
  still runs (real MiniLM embeddings are an optional extra).

See `benchmarks/golden_self.json` for the golden queries and
`.github/workflows/nightly.yml` for the scheduled run.
```
