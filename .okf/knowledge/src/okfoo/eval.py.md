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
  at: '2026-12-09T23:24:25+00:00'
sources:
- id: source
  resource: /src/okfoo/eval.py
  title: src/okfoo/eval.py
  last_modified: '2026-12-09T23:24:25+00:00'
x-okfoo-source-hash: c580cdf337bbbeac086d0a5d7951f2e46963ea7b2f2471efcbb5f8bf4f4020ec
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
| Bytes | 14022 |
| Lines | 452 |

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
| function | `_unique_hits` | 149 |
| function | `_score` | 163 |
| function | `_semantic_hits` | 188 |
| function | `evaluate` | 202 |
| class | `GroupedCaseResult` | 269 |
| class | `GroupedAggregate` | 281 |
| method | `GroupedAggregate.from_cases` | 292 |
| class | `GroupedEvalReport` | 306 |
| method | `GroupedEvalReport.to_dict` | 315 |
| function | `_group_metrics` | 327 |
| function | `evaluate_grouped` | 370 |

## API Documentation

````text
[module] eval

Retrieval evaluation against a golden query set.

Scores lexical, semantic and hybrid retrieval with Recall@K, Precision@K, MRR
and NDCG@K, mirroring okf's ``okf eval`` command.

[class] EvalCase

One golden query.

[class] GoldenSet

A golden query benchmark.

[method] GoldenSet.load

Load a golden set from JSON.

[class] CaseResult

Scored outcome for one case.

[class] Aggregate

Mean metrics over a set of cases.

[class] EvalReport

Full benchmark output for one strategy.

[method] EvalReport.to_dict

Return a JSON-serialisable report.

[function] _unique_hits

Keep the first (best-ranked) chunk hit per concept.

[function] evaluate

Evaluate one or more retrieval strategies against a golden set.

Args:
    concepts: Bundle concepts.
    golden: Golden queries.
    strategies: Strategies to score.
    store: Optional persisted vector store for semantic/hybrid runs.
    embedder: Embedder matching ``store``.

Returns:
    One :class:`EvalReport` per strategy.

[class] GroupedCaseResult

Scored outcome for one grouped case.

[class] GroupedAggregate

Mean grouped metrics over positive cases.

[class] GroupedEvalReport

Grouped-projection evaluation for one strategy.

[method] GroupedEvalReport.to_dict

Return a JSON-serialisable report.

[function] evaluate_grouped

Evaluate grouped projections with source recall, group NDCG, diversity.

Args:
    concepts: Bundle concepts.
    golden: Golden queries.
    group_by: Grouping dimension.
    strategies: Strategies to score.
    store: Optional persisted vector store.
    embedder: Embedder matching ``store``.

Returns:
    One :class:`GroupedEvalReport` per strategy.
````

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
from okfoo.search import BM25Index, SearchHit, fuse_hits, group_hits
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
            "aggregate": self.aggregate.__dict__,
            "aggregate_positive": self.aggregate_positive.__dict__,
            "cases": [case.__dict__ for case in self.cases],
        }


@beartype
def _identifiers(concept: Concept) -> set[str]:
    values: set[str] = set()
    if concept.concept_id:
        values.add(concept.concept_id)
        values.add(Path(concept.concept_id).name)
    if concept.path is not None:
        values.add(concept.path.name)
        values.add(concept.path.stem)
        values.add(str(concept.path))
    return values


@beartype
def _matches(expected: str, concept: Concept) -> bool:
    if expected in _identifiers(concept):
        return True
    # Accept paths that end with the expected relative document.
    return bool(concept.concept_id and concept.concept_id.endswith(expected))


@beartype
def _unique_hits(hits: list[SearchHit]) -> list[SearchHit]:
    """Keep the first (best-ranked) chunk hit per concept."""
    seen: set[int] = set()
    result: list[SearchHit] = []
    for hit in hits:
        key = id(hit.concept)
        if key in seen:
            continue
        seen.add(key)
        result.append(hit)
    return result


@beartype
def _score(
    expected: tuple[str, ...], hits: list[SearchHit], k: int
) -> tuple[float, float, float, float, str]:
    if not expected:
        return (0.0, 0.0, 0.0, 0.0, hits[0].title if hits else "")
    retrieved = hits[:k]
    relevant = [
        1 if any(_matches(e, h.concept) for e in expected) else 0 for h in retrieved
    ]
    found = sum(1 for h in retrieved if any(_matches(e, h.concept) for e in expected))
    recall = found / len(expected)
    precision = found / k if k else 0.0
    mrr = 0.0
    for rank, flag in enumerate(relevant, start=1):
        if flag:
            mrr = 1.0 / rank
            break
    dcg = sum(flag / math.log2(rank + 1) for rank, flag in enumerate(relevant, start=1))
    ideal = sum(1 / math.log2(rank + 1) for rank in range(1, min(len(expected), k) + 1))
    ndcg = dcg / ideal if ideal else 0.0
    top1 = retrieved[0].title if retrieved else ""
    return (recall, precision, mrr, ndcg, top1)


@beartype
def _semantic_hits(
    query: str,
    concepts: list[Concept],
    k: int,
    store: VectorStore | None,
    embedder: Embedder | None,
) -> list[SearchHit]:
    if store is not None and embedder is not None:
        by_id = {c.concept_id: c for c in concepts if c.concept_id}
        return search_hits(store, embedder, query, by_id, top_k=k)
    return search_concepts(concepts, query, top_k=k, semantic=True)


@beartype
def evaluate(
    concepts: list[Concept],
    golden: GoldenSet,
    *,
    strategies: tuple[Strategy, ...] = ("lexical",),
    store: VectorStore | None = None,
    embedder: Embedder | None = None,
) -> list[EvalReport]:
    """Evaluate one or more retrieval strategies against a golden set.

    Args:
        concepts: Bundle concepts.
        golden: Golden queries.
        strategies: Strategies to score.
        store: Optional persisted vector store for semantic/hybrid runs.
        embedder: Embedder matching ``store``.

    Returns:
        One :class:`EvalReport` per strategy.
    """
    reports: list[EvalReport] = []
    lexical_index = BM25Index.build(concepts) if "lexical" in strategies else None

    for strategy in strategies:
        report = EvalReport(strategy=strategy, k=golden.k)
        for case in golden.cases:
            if strategy == "lexical":
                assert lexical_index is not None
                hits = _unique_hits(lexical_index.search(case.query, top_k=golden.k))
            elif strategy == "semantic":
                hits = _semantic_hits(case.query, concepts, golden.k, store, embedder)
            else:
                assert lexical_index is not None
                lexical_hits = _unique_hits(
                    lexical_index.search(case.query, top_k=golden.k * 4)
                )
                semantic_hits = _semantic_hits(
                    case.query, concepts, golden.k * 4, store, embedder
                )
                hits = fuse_hits(lexical_hits, semantic_hits, top_k=golden.k)
            recall, precision, mrr, ndcg, top1 = _score(
                case.expected_docs, hits, golden.k
            )
            report.cases.append(
                CaseResult(
                    query=case.query,
                    results=[hit.path for hit in hits[: golden.k]],
                    recall=recall,
                    precision=precision,
                    mrr=mrr,
                    ndcg=ndcg,
                    top1=top1,
                )
            )
        report.aggregate = Aggregate.from_cases(report.cases)
        report.aggregate_positive = Aggregate.from_cases(
            [
                c
                for c, g in zip(report.cases, golden.cases, strict=True)
                if g.expected_docs
            ]
        )
        reports.append(report)
    return reports


@dataclass
class GroupedCaseResult:
    """Scored outcome for one grouped case."""

    query: str
    groups: int
    relevant_source_recall: float
    group_ndcg: float
    diversity: float
    same_source_occupancy: float


@dataclass
class GroupedAggregate:
    """Mean grouped metrics over positive cases."""

    relevant_source_recall: float = 0.0
    group_ndcg: float = 0.0
    diversity: float = 0.0
    same_source_occupancy: float = 0.0
    cases: int = 0

    @classmethod
    @beartype
    def from_cases(cls, cases: list[GroupedCaseResult]) -> GroupedAggregate:
        if not cases:
            return cls()
        n = len(cases)
        return cls(
            relevant_source_recall=sum(c.relevant_source_recall for c in cases) / n,
            group_ndcg=sum(c.group_ndcg for c in cases) / n,
            diversity=sum(c.diversity for c in cases) / n,
            same_source_occupancy=sum(c.same_source_occupancy for c in cases) / n,
            cases=n,
        )


@dataclass
class GroupedEvalReport:
    """Grouped-projection evaluation for one strategy."""

    strategy: str
    group_by: str
    k: int
    cases: list[GroupedCaseResult] = field(default_factory=list)
    aggregate: GroupedAggregate = field(default_factory=GroupedAggregate)

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable report."""
        return {
            "strategy": self.strategy,
            "group_by": self.group_by,
            "k": self.k,
            "aggregate": self.aggregate.__dict__,
            "cases": [case.__dict__ for case in self.cases],
        }


@beartype
def _group_metrics(
    groups: dict[str, list[SearchHit]], expected: tuple[str, ...], k: int
) -> tuple[float, float, float, float]:
    top = list(groups.items())[:k]
    if expected:
        covered = sum(
            1
            for expected_doc in expected
            if any(
                _matches(expected_doc, hit.concept)
                for _, members in top
                for hit in members
            )
        )
        recall = covered / len(expected)
    else:
        recall = 1.0

    gains: dict[str, int] = {}
    for key, members in top:
        gain = sum(
            1
            for expected_doc in expected
            if any(_matches(expected_doc, hit.concept) for hit in members)
        )
        if gain > 0:
            gains[key] = gain
    actual = sum(gain / math.log2(rank + 2) for rank, gain in enumerate(gains.values()))
    ideal_gains = sorted(gains.values(), reverse=True)[:k]
    ideal = sum(gain / math.log2(rank + 2) for rank, gain in enumerate(ideal_gains))
    ndcg = actual / ideal if ideal else 0.0

    total = sum(len(members) for members in groups.values())
    diversity = len(groups) / total if total else 0.0
    occupancy = (
        max((len(members) for members in groups.values()), default=0) / total
        if total
        else 0.0
    )
    return recall, ndcg, diversity, occupancy


@beartype
def evaluate_grouped(
    concepts: list[Concept],
    golden: GoldenSet,
    *,
    group_by: Literal["concept", "source", "folder"] = "source",
    strategies: tuple[Strategy, ...] = ("lexical",),
    store: VectorStore | None = None,
    embedder: Embedder | None = None,
) -> list[GroupedEvalReport]:
    """Evaluate grouped projections with source recall, group NDCG, diversity.

    Args:
        concepts: Bundle concepts.
        golden: Golden queries.
        group_by: Grouping dimension.
        strategies: Strategies to score.
        store: Optional persisted vector store.
        embedder: Embedder matching ``store``.

    Returns:
        One :class:`GroupedEvalReport` per strategy.
    """
    reports: list[GroupedEvalReport] = []
    lexical_index = BM25Index.build(concepts) if "lexical" in strategies else None
    for strategy in strategies:
        report = GroupedEvalReport(strategy=strategy, group_by=group_by, k=golden.k)
        for case in golden.cases:
            if strategy == "lexical":
                assert lexical_index is not None
                hits = _unique_hits(
                    lexical_index.search(case.query, top_k=golden.k * 4)
                )
            elif strategy == "semantic":
                hits = _semantic_hits(
                    case.query, concepts, golden.k * 4, store, embedder
                )
            else:
                assert lexical_index is not None
                lexical_hits = _unique_hits(
                    lexical_index.search(case.query, top_k=golden.k * 4)
                )
                semantic_hits = _semantic_hits(
                    case.query, concepts, golden.k * 4, store, embedder
                )
                hits = fuse_hits(lexical_hits, semantic_hits, top_k=golden.k * 4)
            groups = group_hits(hits, group_by=group_by)
            recall, ndcg, diversity, occupancy = _group_metrics(
                groups, case.expected_docs, golden.k
            )
            report.cases.append(
                GroupedCaseResult(
                    query=case.query,
                    groups=len(groups),
                    relevant_source_recall=recall,
                    group_ndcg=ndcg,
                    diversity=diversity,
                    same_source_occupancy=occupancy,
                )
            )
        report.aggregate = GroupedAggregate.from_cases(
            [
                case
                for case, golden_case in zip(report.cases, golden.cases, strict=True)
                if golden_case.expected_docs
            ]
        )
        reports.append(report)
    return reports


__all__ = [
    "Aggregate",
    "CaseResult",
    "EvalCase",
    "EvalReport",
    "GoldenSet",
    "GroupedAggregate",
    "GroupedCaseResult",
    "GroupedEvalReport",
    "Strategy",
    "evaluate",
    "evaluate_grouped",
]
```
