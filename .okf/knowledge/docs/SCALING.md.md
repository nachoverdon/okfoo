---
type: Document
title: SCALING.md
description: Document file docs/SCALING.md (markdown).
resource: /docs/SCALING.md
tags:
- markdown
- document
generated:
  by: okfoo/scanner
  at: '2026-12-10T10:30:59+00:00'
sources:
- id: source
  resource: /docs/SCALING.md
  title: docs/SCALING.md
  last_modified: '2026-12-10T10:30:59+00:00'
x-okfoo-source-hash: ec82d2b623b3a20cf4e0bc5b4f26c5e40a5e6ed9a768ce4c2fdffd21f6d7128a
---

# Overview

Auto-generated concept for `docs/SCALING.md`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Document |
| Language | markdown |
| Path | `docs/SCALING.md` |
| Bytes | 3092 |
| Lines | 72 |

## Content

Excerpt of `docs/SCALING.md` (captured at generation).

```markdown
# Scaling

This page records Stage 4 scale measurements and the resulting decisions.

## Method

```bash
JOBS=8 RUNS=1 scripts/scale-bench.sh /path/to/repo /tmp/okfoo-bundle
```

`scripts/scale-bench.sh` writes the bundle and incremental state under `/tmp`,
so the target repository is not modified. It reports the real `sync` wall time
and the JSON output of `okfoo bench`.

Caveat: `okfoo bench` measures Python peak allocation with `tracemalloc`, which
adds noticeable overhead to scan/render/vector/search timings. Treat those as
upper bounds and use the real `sync_seconds` for end-to-end claims.

## Results

| Repository | Files / concepts | Bundle | `sync` | `scan` | `render` | `vector` | BM25 search (cold → warm) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| okfoo (self) | 90 | 2.0 MB | ~2 s | 0.12 s | 2.0 s | 1.2 s (hash) / 10 s (ONNX) | 0.56 s → 0.48 s |
| Flask | 208 | 1.7 MB | 1 s | 0.31 s | 2.8 s | 2.2 s (hash) | 1.4 s |
| Django (capped at 5,000) | 5,000 | 42 MB | 12 s | 11.6 s | 68.5 s | 55 s (hash) | 12.8 s → 7.7 s |

The Django run hit the default `max_files=5000` cap; the repository has ~7,100
files. Use `okfoo sync --max-files N` for larger trees.

## Where the time goes at 5,000 concepts

A profile of a warm Django search (`load_bundle` → cache load → query):

```
load_bundle   5.32 s
load_or_build 1.93 s
search        0.01 s
chunks        7,442
```

The search itself is negligible. The cost is **parsing every concept file on
every command** (`load_bundle`) plus reconstructing the BM25 cache. The exact
vector scan is not the bottleneck.

## Decisions

- **Keep the exact vector scan.** HNSW would not fix the dominant cost
  (concept loading / BM25 cache reconstruction) and would add approximation.
- **Do not add HNSW in Stage 4** unless a future profile shows vector scoring
  dominating after the loading path is optimized.
- **Next optimization (Stage 4 follow-up):** a bundle fingerprint plus a
  lightweight cached search index so lexical search does not parse every
  concept file. The cache already stores chunk text and concept IDs; search
  only needs a minimal concept shell to render hits.
- **Validation cache:** the whole-run cache is sufficient at this scale. A
  per-file cache is only worth adding if validation dominates on 10k+ file
  trees after the search/load path is fixed.
- **`--jobs`:** threads help I/O, but rendering remains CPU-bound (AST/doc
  extraction). At 5,000 files, `--jobs 8` keeps full sync near 12 s on the
  test machine.

## Recommended limits (current release)

| Repository size | Recommendation |
| --- | --- |
| < 500 concepts | Defaults; exact scan and warm caches are fast. |
| 500–2,000 concepts | Use `--jobs 4–8`; keep caches enabled. |
| 2,000–5,000 concepts | Expect multi-second search; run `okfoo sync` in CI/pre-commit, not interactively. |
| > 5,000 concepts | Raise `--max-files` deliberately and budget for the loading optimization. |

These are guidance, not hard limits. Re-run `scripts/scale-bench.sh` on your
own hardware before making deployment decisions.
```
