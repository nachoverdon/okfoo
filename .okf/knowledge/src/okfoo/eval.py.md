---
type: Source
title: eval.py
description: Source file src/okfoo/eval.py (python).
resource: /src/okfoo/eval.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /src/okfoo/eval.py
  title: src/okfoo/eval.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: db15594a8ca8e3fb627be725b955ad30dcfa00a83578c1403aa3f045506b3838
okf_id: okf_7bd9a8e140f3217e2395c588724f71ac
---

# Overview

Auto-generated concept for `src/okfoo/eval.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/eval.py` |
| Bytes | 7870 |
| Lines | 260 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `EvalCase` | 27 |
| class | `GoldenSet` | 35 |
| method | `GoldenSet.load` | 44 |
| class | `CaseResult` | 69 |
| class | `Aggregate` | 82 |
| method | `Aggregate.from_cases` | 93 |
| class | `EvalReport` | 107 |
| method | `EvalReport.to_dict` | 116 |
| function | `_identifiers` | 128 |
| function | `_matches` | 141 |
| function | `_score` | 149 |
| function | `_semantic_hits` | 174 |
| function | `evaluate` | 188 |

## Content

Excerpt of `src/okfoo/eval.py` (captured at generation).

```python
"""Retrieval evaluation against a golden query set.

Scores lexical, semantic and hybrid retrieval with Recall@K, Precision@K, MRR
and NDCG@K, mirroring okf's ``okf eval`` command.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

from beartype import beartype

from okfoo.embeddings import Embedder
from okfoo.search import BM25Index, SearchHit, fuse_hits
from okfoo.search import search as search_concepts
from okfoo.spec import Concept
from okfoo.vector import VectorStore, search_hits

Strategy = Literal["lexical", "semantic", "hybrid"]


@dataclass(frozen=True)
class EvalCase:
    """One golden query."""

    query: str
    expected_docs: tuple[str, ...]


@dataclass(frozen=True)
class GoldenSet:
    """A golden query benchmark."""

    cases: tuple[EvalCase, ...]
    k: int = 5
    description: str = ""

    @classmethod
    @beartype
    def load(cls, path: Path) -> GoldenSet:
        """Load a golden set from JSON."""
        payload = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(payload, dict):
            raise ValueError(f"{path}: golden set must be a JSON object")
        cases: list[EvalCase] = []
        for raw in payload.get("cases", []):
            if not isinstance(raw, dict):
                continue
            query = raw.get("query")
            expected = raw.get("expected_docs", [])
            if not isinstance(query, str) or not isinstance(expected, list):
                continue
            cases.append(
                EvalCase(query=query, expected_docs=tuple(str(e) for e in expected))
            )
        k = payload.get("k", 5)
        return cls(
            cases=tuple(cases),
            k=int(k) if isinstance(k, int) and k > 0 else 5,
            description=str(payload.get("description", "")),
        )


@dataclass
class CaseResult:
    """Scored outcome for one case."""

    query: str
    results: list[str]
    recall: float
    precision: float
    mrr: float
    ndcg: float
    top1: str


@dataclass
class Aggregate:
    """Mean metrics over a set of cases."""

    recall: float = 0.0
    precision: float = 0.0
    mrr: float = 0.0
    ndcg: float = 0.0
    cases: int = 0

    @classmethod
    @beartype
    def from_cases(cls, cases: list[CaseResult]) -> Aggregate:
        if not cases:
            return cls()
        n = len(cases)
        return cls(
            recall=sum(c.recall for c in cases) / n,
            precision=sum(c.precision for c in cases) / n,
            mrr=sum(c.mrr for c in cases) / n,
            ndcg=sum(c.ndcg for c in cases) / n,
            cases=n,
        )


@dataclass
class EvalReport:
    """Full benchmark output for one strategy."""

    strategy: str
    k: int
    cases: list[CaseResult] = field(default_factory=list)
    aggregate: Aggregate = field(default_factory=Aggregate)
    aggregate_positive: Aggregate = field(default_factory=Aggregate)

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable report."""
        return {
            "strategy": self.strategy,
            "k": self.k,
```
