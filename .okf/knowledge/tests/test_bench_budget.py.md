---
type: Source
title: test_bench_budget.py
description: Source file tests/test_bench_budget.py (python).
resource: /tests/test_bench_budget.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T13:34:30+00:00'
sources:
- id: source
  resource: /tests/test_bench_budget.py
  title: tests/test_bench_budget.py
  last_modified: '2026-12-10T13:34:30+00:00'
x-okfoo-source-hash: 079a2c52d700ec4fac37f46f665b66f8bb3e40449bf699da0cd34f4ba4859a3b
---

# Overview

Auto-generated concept for `tests/test_bench_budget.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_bench_budget.py` |
| Bytes | 2386 |
| Lines | 77 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_result` | 13 |
| function | `test_load_budget` | 23 |
| function | `test_load_budget_rejects_invalid_shape` | 39 |
| function | `test_budget_failures_reports_time_and_memory` | 46 |
| function | `test_budget_failures_passes_within_limits` | 61 |
| function | `test_budget_failures_rejects_unknown_names` | 66 |
| function | `test_budget_failures_ignores_skipped_benchmarks` | 72 |

## API Documentation

````text
[module] test_bench_budget

Tests for the performance budget gate.
````

## Content

Excerpt of `tests/test_bench_budget.py` (captured at generation).

```python
"""Tests for the performance budget gate."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from okfoo.bench import BenchResult, Budget, budget_failures, load_budget


def _result(name: str, median: float, peak: float) -> BenchResult:
    return BenchResult(
        name=name,
        runs=1,
        median_seconds=median,
        min_seconds=median,
        peak_mb=peak,
    )


def test_load_budget(tmp_path: Path) -> None:
    path = tmp_path / "budget.json"
    path.write_text(
        json.dumps(
            {
                "scan": {"max_median_seconds": 2, "max_peak_mb": 100},
                "search (BM25)": {"max_median_seconds": 1.5, "max_peak_mb": 50},
            }
        ),
        encoding="utf-8",
    )
    budgets = load_budget(path)
    assert budgets["scan"] == Budget(2.0, 100.0)
    assert budgets["search (BM25)"].max_median_seconds == 1.5


def test_load_budget_rejects_invalid_shape(tmp_path: Path) -> None:
    path = tmp_path / "budget.json"
    path.write_text('{"scan": {"max_median_seconds": "fast"}}', encoding="utf-8")
    with pytest.raises(ValueError, match="max_median_seconds"):
        load_budget(path)


def test_budget_failures_reports_time_and_memory() -> None:
    results = [
        _result("scan", median=3.0, peak=150.0),
        _result("search (BM25)", median=0.5, peak=10.0),
    ]
    budgets = {
        "scan": Budget(2.0, 100.0),
        "search (BM25)": Budget(1.0, 50.0),
    }
    failures = budget_failures(results, budgets)
    assert len(failures) == 2
    assert "scan: median" in failures[0]
    assert "scan: peak" in failures[1]


def test_budget_failures_passes_within_limits() -> None:
    results = [_result("scan", median=0.1, peak=10.0)]
    assert budget_failures(results, {"scan": Budget(1.0, 100.0)}) == []


def test_budget_failures_rejects_unknown_names() -> None:
    results = [_result("scan", median=0.1, peak=10.0)]
    failures = budget_failures(results, {"scna": Budget(1.0, 100.0)})
    assert failures == ["scna: budget names an unknown benchmark"]


def test_budget_failures_ignores_skipped_benchmarks() -> None:
    results = [_result("validate", median=0.0, peak=0.0)]
    results[0] = BenchResult(
        "validate", runs=0, median_seconds=0, min_seconds=0, peak_mb=0
    )
    assert budget_failures(results, {"validate": Budget(0.1, 1.0)}) == []
```
