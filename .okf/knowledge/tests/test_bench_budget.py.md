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
  at: '2026-12-10T16:11:25+00:00'
sources:
- id: source
  resource: /tests/test_bench_budget.py
  title: tests/test_bench_budget.py
  last_modified: '2026-12-10T16:11:25+00:00'
x-okfoo-source-hash: 5dfa3ccf662943c6303cdd171b1aed26e6a352c42150d247f06433d7cb39b1b1
---

# Overview

Auto-generated concept for `tests/test_bench_budget.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_bench_budget.py` |
| Bytes | 4225 |
| Lines | 137 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_result` | 20 |
| function | `test_load_budget` | 30 |
| function | `test_load_budget_rejects_invalid_shape` | 46 |
| function | `test_budget_failures_reports_time_and_memory` | 53 |
| function | `test_budget_failures_passes_within_limits` | 68 |
| function | `test_budget_failures_rejects_unknown_names` | 73 |
| function | `test_budget_failures_ignores_skipped_benchmarks` | 79 |
| function | `test_load_budget_rejects_bad_json` | 87 |
| function | `test_load_budget_rejects_non_object` | 94 |
| function | `test_load_budget_rejects_bad_entry` | 101 |
| function | `test_load_budget_rejects_missing_peak` | 108 |
| function | `test_load_budget_rejects_negative_values` | 115 |
| function | `test_benchmark_without_manifest_and_skipped_table` | 125 |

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

from okfoo.bench import (
    BenchResult,
    Budget,
    benchmark,
    budget_failures,
    format_table,
    load_budget,
)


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


def test_load_budget_rejects_bad_json(tmp_path: Path) -> None:
    path = tmp_path / "budget.json"
    path.write_text("{", encoding="utf-8")
    with pytest.raises(ValueError, match="cannot read"):
        load_budget(path)


def test_load_budget_rejects_non_object(tmp_path: Path) -> None:
    path = tmp_path / "budget.json"
    path.write_text("[]", encoding="utf-8")
    with pytest.raises(ValueError, match="must be a JSON object"):
        load_budget(path)


def test_load_budget_rejects_bad_entry(tmp_path: Path) -> None:
    path = tmp_path / "budget.json"
    path.write_text('{"scan": []}', encoding="utf-8")
    with pytest.raises(ValueError, match="must be an object"):
        load_budget(path)


def test_load_budget_rejects_missing_peak(tmp_path: Path) -> None:
    path = tmp_path / "budget.json"
    path.write_text('{"scan": {"max_median_seconds": 1}}', encoding="utf-8")
    with pytest.raises(ValueError, match="max_peak_mb"):
        load_budget(path)


def test_load_budget_rejects_negative_values(tmp_path: Path) -> None:
    path = tmp_path / "budget.json"
    path.write_text(
        '{"scan": {"max_median_seconds": -1, "max_peak_mb": 1}}',
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match=">= 0"):
        load_budget(path)


def test_benchmark_without_manifest_and_skipped_table(tmp_path: Path) -> None:
    (tmp_path / "app.py").write_text("x = 1\n", encoding="utf-8")
    results = benchmark(
        tmp_path,
        bundle=Path("missing-bundle"),
        manifest=Path("missing.yaml"),
        runs=1,
    )
    skipped = next(result for result in results if result.name == "validate")
    assert skipped.runs == 0
    table = format_table(results)
    assert "skipped: no manifest" in table
    assert "validate" in table
```
