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
  at: '2026-12-10T13:34:30+00:00'
sources:
- id: source
  resource: /docs/PERFORMANCE.md
  title: docs/PERFORMANCE.md
  last_modified: '2026-12-10T13:34:30+00:00'
x-okfoo-source-hash: 34533d638d096f132d9289825965085382e69f6b970987e28c8d549ad941ab9f
---

# Overview

Auto-generated concept for `docs/PERFORMANCE.md`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Document |
| Language | markdown |
| Path | `docs/PERFORMANCE.md` |
| Bytes | 6647 |
| Lines | 156 |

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

## Baseline — self-bundle (v0.4.0-dev)

- 90 concepts, 2.0 MB bundle, including full Markdown documents, source
  excerpts and extracted API documentation.
- Python 3.12, Linux x86_64.

| Operation | Median | Min | Peak MB |
| --- | ---: | ---: | ---: |
| `scan` (auto jobs) | 0.121 s | 0.114 s | 0.85 |
| `sync (render)` | 2.03 s | 2.02 s | 10.59 |
| `validate` (cold) | 0.61 s | 0.60 s | 0.45 |
| `vector index --embedder hash` | 1.23 s | 1.19 s | 3.19 |
| `search` BM25 (cold) | 0.74 s | 0.74 s | 3.25 |

### Cache effects

| Operation | Cold | Warm cache | Saving |
| --- | ---: | ---: | ---: |
| `validate --strict` | 0.48 s | 0.35 s | ~27% |
| `search "validate bundle"` | 0.56 s | 0.48 s | ~14% |

Caches live under `.okfoo/` (ignored by Git):

- `.okfoo/validation-cache.json` — whole-run diagnostics keyed by manifest
  content and file size/mtime.
- `.okf/knowledge/.okfoo/bm25.json` — token counts and chunk text keyed by
  concept content.
- `.okf/knowledge/.okfoo/vector.json` — embeddings keyed by content hash;
  `vector index --incremental` re-embeds only changed chunks.

## Semantic retrieval (ONNX MiniLM)

- Backend: `okfoo[onnx]` (`onnxruntime`, `tokenizers`, `numpy`,
  `huggingface-hub`), model `sentence-transformers/all-MiniLM-L6-v2`
  (`onnx/model.onnx` + `tokenizer.json`).
- Model cache: `~/.cache/okfoo/onnx-minilm` (override with
  `OKFOO_ONNX_CACHE`), ~174 MB including the Hugging Face cache.
- Build: first run ~13 s including model download; rebuild ~10 s for 150
  chunks on the self-bundle. Index size ~2.0 MB.

Golden set `benchmarks/golden_semantic.json` (11 natural-language queries,
K=5):

| Strategy | Recall@5 | MRR | NDCG |
| --- | ---: | ---: | ---: |
| lexical | 0.7273 | 0.6212 | 0.6204 |
| semantic | **0.9545** | 0.7879 | 0.8189 |
| hybrid | 0.9091 | **0.9091** | **0.8514** |

The weekly `Semantic` workflow runs `okfoo vector index --embedder onnx` and
gates semantic+hybrid metrics. Lexical-only CI remains the fast gate.

## Performance budget

`benchmarks/budgets.json` records generous regression ceilings for the
self-bundle. CI runs:

```bash
okfoo bench --runs 1 --budget benchmarks/budgets.json
```

The gate is intentionally coarse: it catches order-of-magnitude regressions
without failing on shared-runner noise. Raise a budget only with a measurement
in the pull request.

## Observations

1. **Rendering dominates `sync`.** The cost is per-file work: reading, symbol
   extraction (Python AST or regex), excerpt capture and YAML serialization.
   `--jobs` does not help at 90 files because thread overhead and the GIL
   outweigh the parallel I/O; it is intended for large, I/O-heavy repositories.
2. **Exact vector scan is fine at this scale.** Hash indexing 90 concepts takes
   ~1.2 s; querying is a linear cosine pass. HNSW would add a dependency and
   approximation for no measured benefit here.
3. **Caches pay off on repeated runs.** Validation and search caches are
   content-keyed, so watch loops, pre-commit and repeated CI runs reuse them.
4. **The bundle is moderate.** 2.0 MB for 90 concepts, including full Markdown
   documents and bounded source excerpts.

## Tuning

- **Large repositories:** use `okfoo sync --jobs N` (defaults to CPU count).
  Start with 4–8; threads help when file reads dominate, not when AST parsing
  dominates.
- **Repeated validation:** leave the cache enabled (default). Use
  `--no-cache` only when debugging cache invalidation.
- **Repeated search:** the BM25 cache is enabled by default; `--no-cache`
  bypasses it.
- **Large code files:** `okfoo sync --api-concepts` adds one concept per
  public symbol above `--api-min-lines` (default 400). It is opt-in because the
  extra granularity increases both render time and bundle size; tune
  `--api-max-per-file` to bound it.
- **Semantic search:** `vector index --incremental` reuses unchanged vectors.
  `--embedder hash` is offline and deterministic; `minilm` needs the
  `[semantic]` extra.
- **Bundle size:** source excerpts are 500 lines / 20k chars per code file;
  Markdown documents are included in full up to 200k chars. Lower these
  constants in `generate.py` for very large monorepos.

## HNSW decision

**Keep the exact scan.** Stage 4 measurements on a 5,000-concept Django tree
showed that concept loading and BM25 cache reconstruction dominate, while the
vector scan itself is negligible (see [Scaling](SCALING.md)). HNSW would not
address the bottleneck.

Revisit when any of these holds on the target hardware *after* the loading path
is optimized:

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
- Weekly: the `Semantic` workflow builds an ONNX MiniLM index and gates
  semantic+hybrid retrieval (`Recall@5 ≥ 0.85`, `MRR ≥ 0.75`, `NDCG ≥ 0.75`).

See `benchmarks/golden_self.json` for the golden queries and
`.github/workflows/nightly.yml` for the scheduled run.
```
