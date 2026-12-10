---
type: Source
title: embeddings.py
description: Source file src/okfoo/embeddings.py (python).
resource: /src/okfoo/embeddings.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T10:41:19+00:00'
sources:
- id: source
  resource: /src/okfoo/embeddings.py
  title: src/okfoo/embeddings.py
  last_modified: '2026-12-10T10:41:19+00:00'
x-okfoo-source-hash: 3ae2148ecf0632755babe2dcc59a8592b84d7ee34ff5ff3f3015400e61d7f654
okf_id: okf_fa06408f0fa312564a40f1930d4c6541
---

# Overview

Auto-generated concept for `src/okfoo/embeddings.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/embeddings.py` |
| Bytes | 10276 |
| Lines | 314 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `Embedder` | 41 |
| method | `Embedder.name` | 45 |
| method | `Embedder.dimension` | 50 |
| method | `Embedder.embed_query` | 54 |
| method | `Embedder.embed_documents` | 58 |
| function | `_normalize` | 64 |
| class | `HashingEmbedder` | 72 |
| method | `HashingEmbedder.__init__` | 80 |
| method | `HashingEmbedder.name` | 87 |
| method | `HashingEmbedder.dimension` | 91 |
| method | `HashingEmbedder._embed` | 95 |
| method | `HashingEmbedder.embed_query` | 107 |
| method | `HashingEmbedder.embed_documents` | 110 |
| class | `SentenceTransformerEmbedder` | 114 |
| method | `SentenceTransformerEmbedder.__init__` | 117 |
| method | `SentenceTransformerEmbedder.name` | 131 |
| method | `SentenceTransformerEmbedder.dimension` | 135 |
| method | `SentenceTransformerEmbedder.embed_query` | 138 |
| method | `SentenceTransformerEmbedder.embed_documents` | 142 |
| class | `OnnxMiniLmEmbedder` | 147 |
| method | `OnnxMiniLmEmbedder.__init__` | 156 |
| method | `OnnxMiniLmEmbedder.name` | 172 |
| method | `OnnxMiniLmEmbedder.dimension` | 176 |
| method | `OnnxMiniLmEmbedder._download` | 180 |
| method | `OnnxMiniLmEmbedder._ensure_loaded` | 191 |
| method | `OnnxMiniLmEmbedder._embed` | 223 |
| method | `OnnxMiniLmEmbedder.embed_query` | 255 |
| method | `OnnxMiniLmEmbedder.embed_documents` | 258 |
| function | `get_embedder` | 263 |

## API Documentation

````text
[module] embeddings

Pluggable text embedders.

Three implementations ship with okfoo:

* :class:`HashingEmbedder` — deterministic, dependency-free feature hashing.
  It is not *semantic*; it is an offline fallback that makes the vector
  pipeline testable and usable without a model download.
* :class:`SentenceTransformerEmbedder` — real MiniLM-style embeddings when the
  optional ``sentence-transformers`` extra is installed.
* :class:`OnnxMiniLmEmbedder` — ONNX Runtime MiniLM embeddings with a local
  model cache, when the optional ``onnx`` extra is installed.

[class] Embedder

Minimal embedding interface used by the vector store.

[method] Embedder.name

Stable identifier recorded in the index metadata.

[method] Embedder.dimension

Vector dimension.

[method] Embedder.embed_query

Embed a single query.

[method] Embedder.embed_documents

Embed a batch of documents.

[class] HashingEmbedder

Deterministic feature-hashing embedder (offline fallback).

Tokens (including identifier sub-words) are hashed into a fixed number of
buckets and L2-normalized. This captures lexical overlap, not meaning; it
exists so the vector pipeline works with no model and in CI.

[class] SentenceTransformerEmbedder

Embedder backed by ``sentence-transformers`` (optional).

[class] OnnxMiniLmEmbedder

Lazy ONNX Runtime MiniLM embedder with a local model cache.

Requires the optional ``onnx`` extra (``onnxruntime``, ``tokenizers``,
``numpy``, ``huggingface-hub``). Model files are downloaded once from
Hugging Face and cached under ``OKFOO_ONNX_CACHE`` (default
``~/.cache/okfoo/onnx-minilm``).

[function] get_embedder

Resolve an embedder by name.

Args:
    kind: ``auto`` (ONNX, then sentence-transformers, then hashing),
        ``onnx`` (ONNX Runtime MiniLM), ``minilm`` (sentence-transformers),
        or ``hash`` (offline fallback).
    model_name: Sentence-transformers model identifier.

Returns:
    An :class:`Embedder`.

Raises:
    ValueError: If ``kind`` is unknown.
````

## Content

Excerpt of `src/okfoo/embeddings.py` (captured at generation).

```python
"""Pluggable text embedders.

Three implementations ship with okfoo:

* :class:`HashingEmbedder` — deterministic, dependency-free feature hashing.
  It is not *semantic*; it is an offline fallback that makes the vector
  pipeline testable and usable without a model download.
* :class:`SentenceTransformerEmbedder` — real MiniLM-style embeddings when the
  optional ``sentence-transformers`` extra is installed.
* :class:`OnnxMiniLmEmbedder` — ONNX Runtime MiniLM embeddings with a local
  model cache, when the optional ``onnx`` extra is installed.
"""

from __future__ import annotations

import hashlib
import math
import os
import shutil
from pathlib import Path
from typing import Any, Protocol, runtime_checkable

from beartype import beartype

from okfoo.plugins import get_registry
from okfoo.search import tokenize

DEFAULT_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
DEFAULT_HASH_DIMENSION = 384
DEFAULT_ONNX_MODEL_FILE = "onnx/model.onnx"
DEFAULT_ONNX_TOKENIZER_FILE = "tokenizer.json"
DEFAULT_ONNX_CACHE = Path(
    os.environ.get(
        "OKFOO_ONNX_CACHE",
        str(Path.home() / ".cache" / "okfoo" / "onnx-minilm"),
    )
)


@runtime_checkable
class Embedder(Protocol):
    """Minimal embedding interface used by the vector store."""

    @property
    def name(self) -> str:
        """Stable identifier recorded in the index metadata."""
        ...

    @property
    def dimension(self) -> int:
        """Vector dimension."""
        ...

    def embed_query(self, text: str) -> list[float]:
        """Embed a single query."""
        ...

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """Embed a batch of documents."""
        ...


@beartype
def _normalize(vector: list[float]) -> list[float]:
    norm = math.sqrt(sum(value * value for value in vector))
    if norm == 0.0:
        return vector
    return [value / norm for value in vector]


@beartype
class HashingEmbedder:
    """Deterministic feature-hashing embedder (offline fallback).

    Tokens (including identifier sub-words) are hashed into a fixed number of
    buckets and L2-normalized. This captures lexical overlap, not meaning; it
    exists so the vector pipeline works with no model and in CI.
    """

    def __init__(
        self, name: str = "hash-384", dimension: int = DEFAULT_HASH_DIMENSION
    ) -> None:
        self._name = name
        self._dimension = dimension

    @property
    def name(self) -> str:
        return self._name

    @property
    def dimension(self) -> int:
        return self._dimension

    @beartype
    def _embed(self, text: str) -> list[float]:
        vector = [0.0] * self._dimension
        tokens = tokenize(text)
        if not tokens:
            return vector
        for token in tokens:
            digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
            index = int.from_bytes(digest[:4], "little") % self._dimension
            sign = 1.0 if digest[4] & 1 else -1.0
            vector[index] += sign
        return _normalize(vector)

    def embed_query(self, text: str) -> list[float]:
        return self._embed(text)

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._embed(text) for text in texts]


class SentenceTransformerEmbedder:
    """Embedder backed by ``sentence-transformers`` (optional)."""

    def __init__(self, model_name: str = DEFAULT_MODEL) -> None:
        try:
            from sentence_transformers import SentenceTransformer  # type: ignore[import-not-found]
        except ImportError as exc:  # pragma: no cover - depends on extra
            raise ImportError(
                "semantic embeddings need the 'semantic' extra: "
                "pip install 'okfoo[semantic]'"
            ) from exc
        self._model = SentenceTransformer(model_name)
        self._name = model_name
        dimension = self._model.get_sentence_embedding_dimension()
        self._dimension = int(dimension) if dimension else 0

    @property
    def name(self) -> str:
        return self._name

    @property
    def dimension(self) -> int:
        return self._dimension

    def embed_query(self, text: str) -> list[float]:
        vector = self._model.encode(text, normalize_embeddings=True)
        return [float(x) for x in vector]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        vectors = self._model.encode(texts, normalize_embeddings=True)
        return [[float(x) for x in vector] for vector in vectors]


class OnnxMiniLmEmbedder:
    """Lazy ONNX Runtime MiniLM embedder with a local model cache.

    Requires the optional ``onnx`` extra (``onnxruntime``, ``tokenizers``,
    ``numpy``, ``huggingface-hub``). Model files are downloaded once from
    Hugging Face and cached under ``OKFOO_ONNX_CACHE`` (default
    ``~/.cache/okfoo/onnx-minilm``).
    """

    def __init__(
        self,
        *,
        cache_dir: Path | None = None,
        repo_id: str = DEFAULT_MODEL,
    ) -> None:
        self._cache_dir = cache_dir or DEFAULT_ONNX_CACHE
        self._repo_id = repo_id
        self._name = f"onnx:{repo_id}"
        self._dimension = DEFAULT_HASH_DIMENSION
        self._session: Any | None = None
        self._tokenizer: Any | None = None
        self._numpy: Any | None = None
        self._input_names: set[str] = set()

    @property
    def name(self) -> str:
        return self._name

    @property
    def dimension(self) -> int:
        return self._dimension

    @beartype
    def _download(self, filename: str) -> Path:
        from huggingface_hub import hf_hub_download  # type: ignore[import-not-found]

        return Path(
            hf_hub_download(
                repo_id=self._repo_id,
                filename=filename,
                cache_dir=str(self._cache_dir / "hf"),
            )
        )

    def _ensure_loaded(self) -> None:
        if self._session is not None:
            return
        try:
            import numpy as np
            import onnxruntime as ort  # type: ignore[import-not-found]
            from tokenizers import Tokenizer  # type: ignore[import-not-found]
        except ImportError as exc:
            raise ImportError(
                "ONNX embeddings need the 'onnx' extra: pip install 'okfoo[onnx]'"
            ) from exc

        self._cache_dir.mkdir(parents=True, exist_ok=True)
        model_path = self._cache_dir / "model.onnx"
        tokenizer_path = self._cache_dir / "tokenizer.json"
        if not model_path.exists():
            shutil.copyfile(self._download(DEFAULT_ONNX_MODEL_FILE), model_path)
        if not tokenizer_path.exists():
            shutil.copyfile(self._download(DEFAULT_ONNX_TOKENIZER_FILE), tokenizer_path)

        session = ort.InferenceSession(
            str(model_path), providers=["CPUExecutionProvider"]
        )
        tokenizer = Tokenizer.from_file(str(tokenizer_path))
        tokenizer.enable_truncation(max_length=256)
        tokenizer.enable_padding()
        self._session = session
        self._tokenizer = tokenizer
        self._numpy = np
        self._input_names = {item.name for item in session.get_inputs()}

    @beartype
    def _embed(self, texts: list[str]) -> list[list[float]]:
        self._ensure_loaded()
        np = self._numpy
        tokenizer = self._tokenizer
        session = self._session
        assert np is not None and tokenizer is not None and session is not None

        encodings = tokenizer.encode_batch(texts)
        ids = np.array([encoding.ids for encoding in encodings], dtype=np.int64)
        mask = np.array(
            [encoding.attention_mask for encoding in encodings], dtype=np.int64
        )
        feeds: dict[str, Any] = {"input_ids": ids, "attention_mask": mask}
        if "token_type_ids" in self._input_names:
            feeds["token_type_ids"] = np.zeros_like(ids)

        outputs = session.run(None, feeds)
        hidden = next(
            (output for output in outputs if getattr(output, "ndim", 0) == 3),
            None,
        )
        if hidden is None:
            raise RuntimeError("ONNX model did not return a 3D hidden state")
        self._dimension = int(hidden.shape[-1])
        mask_float = mask[..., None].astype(np.float32)
        summed = (hidden * mask_float).sum(axis=1)
        counts = np.clip(mask_float.sum(axis=1), 1e-9, None)
        mean = summed / counts
        norms = np.linalg.norm(mean, axis=1, keepdims=True)
        normalized = mean / np.clip(norms, 1e-12, None)
        return normalized.astype(np.float32).tolist()

    def embed_query(self, text: str) -> list[float]:
        return self._embed([text])[0]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self._embed(texts)


@beartype
def get_embedder(kind: str = "auto", *, model_name: str = DEFAULT_MODEL) -> Embedder:
    """Resolve an embedder by name.

    Args:
        kind: ``auto`` (ONNX, then sentence-transformers, then hashing),
            ``onnx`` (ONNX Runtime MiniLM), ``minilm`` (sentence-transformers),
            or ``hash`` (offline fallback).
        model_name: Sentence-transformers model identifier.

    Returns:
        An :class:`Embedder`.

    Raises:
        ValueError: If ``kind`` is unknown.
    """
    if kind == "hash":
        return HashingEmbedder()
    if kind == "onnx":
        return OnnxMiniLmEmbedder()
    if kind == "minilm":
        return SentenceTransformerEmbedder(model_name)
    if kind != "auto":
        factory = get_registry().embedders.get(kind)
        if factory is not None:
            return factory()
        raise ValueError(f"unknown embedder {kind!r}")
    try:
        import numpy  # noqa: F401
        import onnxruntime  # noqa: F401
        import tokenizers  # noqa: F401
    except ImportError:
        pass
    else:
        return OnnxMiniLmEmbedder()
    try:
        return SentenceTransformerEmbedder(model_name)
    except ImportError:
        return HashingEmbedder()


__all__ = [
    "DEFAULT_HASH_DIMENSION",
    "DEFAULT_MODEL",
    "DEFAULT_ONNX_CACHE",
    "DEFAULT_ONNX_MODEL_FILE",
    "DEFAULT_ONNX_TOKENIZER_FILE",
    "Embedder",
    "HashingEmbedder",
    "OnnxMiniLmEmbedder",
    "SentenceTransformerEmbedder",
    "get_embedder",
]
```
