---
type: Source
title: bench.py
description: Source file src/okfoo/bench.py (python).
resource: /src/okfoo/bench.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T13:34:30+00:00'
sources:
- id: source
  resource: /src/okfoo/bench.py
  title: src/okfoo/bench.py
  last_modified: '2026-12-10T13:34:30+00:00'
x-okfoo-source-hash: c4c2f05eace38dfc1fe6a6b22e7f7b6fe1682be430a926ff23f37574461f2639
---

# Overview

Auto-generated concept for `src/okfoo/bench.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/bench.py` |
| Bytes | 8145 |
| Lines | 278 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `BenchResult` | 31 |
| class | `Budget` | 43 |
| function | `load_budget` | 51 |
| function | `budget_failures` | 91 |
| function | `_measure` | 128 |
| function | `_bench` | 140 |
| function | `benchmark` | 164 |
| function | `format_table` | 251 |

## API Documentation

````text
[module] bench

Micro-benchmarks for the generation, validation and retrieval pipeline.

Measures the commands most likely to become slow on a large repository:
``scan``, ``sync`` (render-only), ``validate``, ``vector`` and ``search``.
Times are wall-clock medians over several runs; memory is Python peak
allocation via :mod:`tracemalloc` (not RSS).

[class] BenchResult

Result of one benchmarked operation.

[class] Budget

Maximum allowed median time and peak allocation for one benchmark.

[function] load_budget

Load a JSON performance budget.

The file maps benchmark names to ``max_median_seconds`` and
``max_peak_mb`` values, for example::

    {"scan": {"max_median_seconds": 10, "max_peak_mb": 200}}

Args:
    path: Budget JSON file.

Returns:
    Parsed budgets keyed by benchmark name.

Raises:
    ValueError: If the file is not a mapping of valid budgets.

[function] budget_failures

Return human-readable budget violations.

Unknown budget names are reported so a typo cannot silently disable a
gate. Skipped benchmarks (``runs == 0``) are ignored.

Args:
    results: Benchmark results.
    budgets: Budgets loaded by :func:`load_budget`.

Returns:
    One message per violation; empty when every budget passes.

[function] benchmark

Run the standard benchmark suite.

Args:
    repo: Repository root.
    bundle: Bundle path (relative to ``repo`` unless absolute).
    manifest: Manifest path (relative to ``repo`` unless absolute).
    runs: Repetitions per benchmark.
    jobs: Worker threads for scan/generate (0 = CPU count).
    query: Query used for the search benchmark.

Returns:
    One :class:`BenchResult` per operation.

[function] format_table

Render results as a fixed-width table.
````

## Content

Excerpt of `src/okfoo/bench.py` (captured at generation).

```python
"""Micro-benchmarks for the generation, validation and retrieval pipeline.

Measures the commands most likely to become slow on a large repository:
``scan``, ``sync`` (render-only), ``validate``, ``vector`` and ``search``.
Times are wall-clock medians over several runs; memory is Python peak
allocation via :mod:`tracemalloc` (not RSS).
"""

from __future__ import annotations

import gc
import json
import statistics
import time
import tracemalloc
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from beartype import beartype

from okfoo.embeddings import HashingEmbedder
from okfoo.generate import DEFAULT_OUTPUT, generate, git_root, scan_files
from okfoo.parser import load_bundle
from okfoo.search import BM25Index
from okfoo.validate import run_validate
from okfoo.vector import build_store


@dataclass(frozen=True)
class BenchResult:
    """Result of one benchmarked operation."""

    name: str
    runs: int
    median_seconds: float
    min_seconds: float
    peak_mb: float
    detail: str = ""


@dataclass(frozen=True)
class Budget:
    """Maximum allowed median time and peak allocation for one benchmark."""

    max_median_seconds: float
    max_peak_mb: float


@beartype
def load_budget(path: Path) -> dict[str, Budget]:
    """Load a JSON performance budget.

    The file maps benchmark names to ``max_median_seconds`` and
    ``max_peak_mb`` values, for example::

        {"scan": {"max_median_seconds": 10, "max_peak_mb": 200}}

    Args:
        path: Budget JSON file.

    Returns:
        Parsed budgets keyed by benchmark name.

    Raises:
        ValueError: If the file is not a mapping of valid budgets.
    """
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValueError(f"{path}: cannot read performance budget: {exc}") from exc
    if not isinstance(raw, dict):
        raise ValueError(f"{path}: budget must be a JSON object")
    budgets: dict[str, Budget] = {}
    for name, entry in raw.items():
        if not isinstance(entry, dict):
            raise ValueError(f"{path}: budget for {name!r} must be an object")
        seconds = entry.get("max_median_seconds")
        peak = entry.get("max_peak_mb")
        if not isinstance(seconds, (int, float)) or isinstance(seconds, bool):
            raise ValueError(f"{path}: {name!r} needs max_median_seconds")
        if not isinstance(peak, (int, float)) or isinstance(peak, bool):
            raise ValueError(f"{path}: {name!r} needs max_peak_mb")
        if seconds < 0 or peak < 0:
            raise ValueError(f"{path}: {name!r} budget values must be >= 0")
        budgets[str(name)] = Budget(float(seconds), float(peak))
    return budgets


@beartype
def budget_failures(
    results: Sequence[BenchResult], budgets: Mapping[str, Budget]
) -> list[str]:
    """Return human-readable budget violations.

    Unknown budget names are reported so a typo cannot silently disable a
    gate. Skipped benchmarks (``runs == 0``) are ignored.

    Args:
        results: Benchmark results.
        budgets: Budgets loaded by :func:`load_budget`.

    Returns:
        One message per violation; empty when every budget passes.
    """
    by_name = {result.name: result for result in results}
    failures: list[str] = []
    for name in sorted(set(budgets) - set(by_name)):
        failures.append(f"{name}: budget names an unknown benchmark")
    for result in results:
        budget = budgets.get(result.name)
        if budget is None or result.runs == 0:
            continue
        if result.median_seconds > budget.max_median_seconds:
            failures.append(
                f"{result.name}: median {result.median_seconds:.3f}s "
                f"> {budget.max_median_seconds:.3f}s"
            )
        if result.peak_mb > budget.max_peak_mb:
            failures.append(
                f"{result.name}: peak {result.peak_mb:.1f} MB "
                f"> {budget.max_peak_mb:.1f} MB"
            )
    return failures


@beartype
def _measure(func: Callable[[], object]) -> tuple[float, float]:
    gc.collect()
    tracemalloc.start()
    start = time.perf_counter()
    func()
    elapsed = time.perf_counter() - start
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return elapsed, peak / (1024 * 1024)


@beartype
def _bench(
    name: str,
    func: Callable[[], object],
    *,
    runs: int,
    detail: str = "",
) -> BenchResult:
    elapsed: list[float] = []
    peaks: list[float] = []
    for _ in range(max(1, runs)):
        seconds, peak = _measure(func)
        elapsed.append(seconds)
        peaks.append(peak)
    return BenchResult(
        name=name,
        runs=len(elapsed),
        median_seconds=statistics.median(elapsed),
        min_seconds=min(elapsed),
        peak_mb=max(peaks),
        detail=detail,
    )


@beartype
def benchmark(
    repo: Path,
    *,
    bundle: Path = DEFAULT_OUTPUT,
    manifest: Path = Path("okf-base.yaml"),
    runs: int = 3,
    jobs: int = 0,
    query: str = "knowledge",
) -> list[BenchResult]:
    """Run the standard benchmark suite.

    Args:
        repo: Repository root.
        bundle: Bundle path (relative to ``repo`` unless absolute).
        manifest: Manifest path (relative to ``repo`` unless absolute).
        runs: Repetitions per benchmark.
        jobs: Worker threads for scan/generate (0 = CPU count).
        query: Query used for the search benchmark.

    Returns:
        One :class:`BenchResult` per operation.
    """
    root = git_root(repo)
    bundle_path = bundle if bundle.is_absolute() else root / bundle
    manifest_path = manifest if manifest.is_absolute() else root / manifest
    has_manifest = manifest_path.exists()
    concepts = load_bundle(bundle_path) if bundle_path.exists() else []
    embedder = HashingEmbedder()

    results = [
        _bench(
            "scan",
            lambda: scan_files(root, jobs=jobs),
            runs=runs,
            detail=f"jobs={jobs or 'auto'}",
        ),
        _bench(
            "sync (render)",
            lambda: generate(
                root, output=bundle_path, incremental=False, dry_run=True, jobs=jobs
            ),
            runs=runs,
            detail="dry-run",
        ),
    ]

    if has_manifest:
        results.append(
            _bench(
                "validate",
                lambda: run_validate(manifest_path, [bundle_path]),
                runs=runs,
                detail=f"{len(concepts)} concepts",
            )
        )
    else:
        results.append(
            BenchResult(
                "validate",
                runs=0,
                median_seconds=0.0,
                min_seconds=0.0,
                peak_mb=0.0,
                detail="skipped: no manifest",
            )
        )

    results.append(
        _bench(
            "vector (hash)",
            lambda: build_store(concepts, embedder),
            runs=runs,
            detail=f"{len(concepts)} concepts",
        )
    )

    def search_once() -> object:
        index = BM25Index.build(concepts)
        return index.search(query, top_k=10)

    results.append(
        _bench("search (BM25)", search_once, runs=runs, detail=f"q={query!r}")
    )
    return results


@beartype
def format_table(results: list[BenchResult]) -> str:
    """Render results as a fixed-width table."""
    lines = [
        f"{'benchmark':<16} {'runs':>4} {'median':>9} {'min':>9} {'peak MB':>8}  detail",
        "-" * 78,
    ]
    for result in results:
        if result.runs == 0:
            lines.append(
                f"{result.name:<16} {'-':>4} {'-':>9} {'-':>9} {'-':>8}  {result.detail}"
            )
            continue
        lines.append(
            f"{result.name:<16} {result.runs:>4} "
            f"{result.median_seconds:>8.4f}s {result.min_seconds:>8.4f}s "
            f"{result.peak_mb:>8.2f}  {result.detail}"
        )
    return "\n".join(lines)


__all__ = [
    "BenchResult",
    "Budget",
    "benchmark",
    "budget_failures",
    "format_table",
    "load_budget",
]
```
