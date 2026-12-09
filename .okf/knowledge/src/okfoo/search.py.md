---
type: Source
title: search.py
description: Source file src/okfoo/search.py (python).
resource: /src/okfoo/search.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /src/okfoo/search.py
  title: src/okfoo/search.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: 9884ec965f963cd672df94c53ff26dc3c708c2b1a86220e52f0cedd8458019d8
okf_id: okf_20e786a9ff5f30f7f64c594d78a17a0a
---

# Overview

Auto-generated concept for `src/okfoo/search.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/search.py` |
| Bytes | 14930 |
| Lines | 478 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `tokenize` | 42 |
| function | `_cjk_bigrams` | 68 |
| class | `SearchHit` | 76 |
| method | `SearchHit.path` | 87 |
| class | `_Chunk` | 95 |
| class | `BM25Index` | 102 |
| method | `BM25Index.add` | 114 |
| method | `BM25Index.build` | 134 |
| method | `BM25Index.size` | 142 |
| method | `BM25Index.search` | 147 |
| function | `_stem` | 193 |
| function | `_source_of` | 200 |
| function | `_snippet` | 207 |
| class | `SemanticUnavailable` | 225 |
| class | `SemanticIndex` | 230 |
| method | `SemanticIndex._load` | 239 |
| method | `SemanticIndex.add` | 254 |
| method | `SemanticIndex.build` | 267 |
| method | `SemanticIndex.search` | 281 |
| function | `_rrf` | 317 |
| function | `search` | 361 |
| function | `_dedupe_by_concept` | 407 |
| function | `fuse_hits` | 420 |
| function | `group_hits` | 443 |

## Content

Excerpt of `src/okfoo/search.py` (captured at generation).

```python
"""Search an OKF bundle.

Implements the retrieval side of ``superops-team/okf`` in Python:

* BM25 lexical search with identifier sub-word and CJK-bigram tokenization,
* heading-aware chunking for long bodies,
* optional semantic search when ``sentence-transformers``/``numpy`` are
  installed, and
* weighted Reciprocal Rank Fusion (RRF) of the two channels.

The lexical channel is always available; the semantic channel degrades to a
warning when its optional dependencies are missing.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import PurePosixPath
from typing import Literal

from beartype import beartype

from okfoo.importer import chunk_markdown
from okfoo.spec import Concept

Channel = Literal["lexical", "semantic", "both"]

_CAMEL_RE = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")
_SPLIT_RE = re.compile(r"[^0-9A-Za-z\u4e00-\u9fff]+")
_CJK_RE = re.compile(r"[\u4e00-\u9fff]")

RRF_K = 60
DEFAULT_LEXICAL_WEIGHT = 0.5
DEFAULT_SEMANTIC_WEIGHT = 0.5


@beartype
def tokenize(text: str) -> list[str]:
    """Tokenize text for BM25.

    Splits identifiers into sub-words (``okf_semantic_search`` →
    ``okf``/``semantic``/``search``) and CJK runs into overlapping bigrams,
    with no dictionary dependency.

    Args:
        text: Raw text.

    Returns:
        Lower-cased tokens.
    """
    tokens: list[str] = []
    for raw in _SPLIT_RE.split(text):
        if not raw:
            continue
        if _CJK_RE.search(raw):
            tokens.extend(_cjk_bigrams(raw))
            continue
        parts = _CAMEL_RE.sub(" ", raw).replace("_", " ").split()
        tokens.extend(part.lower() for part in parts if part)
    return tokens


@beartype
def _cjk_bigrams(text: str) -> list[str]:
    chars = [c for c in text if _CJK_RE.match(c)]
    if len(chars) == 1:
        return chars
    return ["".join(chars[i : i + 2]) for i in range(len(chars) - 1)]


@dataclass(frozen=True)
class SearchHit:
    """One search result."""

    concept: Concept
    score: float
    channel: Channel = "lexical"
    title: str = ""
    snippet: str = ""
    source: str = ""

    @property
    def path(self) -> str:
        """Bundle-relative concept path."""
        return self.concept.concept_id or (
            str(self.concept.path) if self.concept.path else ""
        )


@dataclass
class _Chunk:
    concept: Concept
    text: str
    title: str


@dataclass
class BM25Index:
    """In-memory BM25 index over concept chunks."""

    k1: float = 1.5
    b: float = 0.75
    _chunks: list[_Chunk] = field(default_factory=list)
    _tf: list[Counter[str]] = field(default_factory=list)
    _lengths: list[int] = field(default_factory=list)
    _df: Counter[str] = field(default_factory=Counter)
    _avg_length: float = 0.0

    @beartype
    def add(self, concept: Concept, *, max_chars: int = 1024) -> None:
        """Index one concept, splitting long bodies on headings."""
        title = concept.title or _stem(concept)
        chunks = chunk_markdown(concept.body, max_chars=max_chars) or [concept.body]
        for chunk in chunks:
            text = f"{title}\n{concept.description or ''}\n{chunk}"
            tokens = tokenize(text)
```
