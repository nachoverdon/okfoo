---
type: Source
title: cache.py
description: Source file src/okfoo/cache.py (python).
resource: /src/okfoo/cache.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T23:36:08+00:00'
sources:
- id: source
  resource: /src/okfoo/cache.py
  title: src/okfoo/cache.py
  last_modified: '2026-12-09T23:36:08+00:00'
x-okfoo-source-hash: 0cda756df2d8d52c8bcaf96564a12adde3e9c1baff49dfd98203efe6e1a737b7
---

# Overview

Auto-generated concept for `src/okfoo/cache.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/cache.py` |
| Bytes | 6382 |
| Lines | 200 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_file_fingerprint` | 32 |
| function | `cache_key` | 41 |
| function | `_default_path` | 76 |
| class | `ValidationCache` | 80 |
| method | `ValidationCache.__init__` | 83 |
| method | `ValidationCache.get` | 100 |
| method | `ValidationCache.put` | 121 |
| function | `run_validate_cached` | 154 |

## API Documentation

````text
[module] cache

Coarse validation cache.

Validation is CPU-bound and deterministic. For repeated runs over an unchanged
bundle (local watch loops, CI, pre-commit), the full diagnostic set can be
reused. The cache key covers the okfoo version, the manifest content, and the
size/mtime of every file under the targets, so any edit invalidates it.

This is intentionally a whole-run cache rather than a per-file cache: it is
simple, safe, and still removes the expensive parse/validate pass when nothing
changed.

[function] cache_key

Compute a deterministic key for a validation run.

Args:
    manifest_path: Manifest file.
    targets: Files or directories to validate.

Returns:
    A hex digest covering the okfoo version, manifest content, and the
    size/mtime of every file under the targets.

[class] ValidationCache

A small LRU-ish JSON cache of validation results.

[function] run_validate_cached

Run validation, reusing a cached result when the inputs are unchanged.

Args:
    manifest_path: Manifest file.
    targets: Files or directories to validate.
    cache_path: Cache location (default: ``<manifest dir>/.okfoo/
        validation-cache.json``).
    use_cache: Set False to bypass read and write.
    vault_index: Optional vault union index (disables caching when set).

Returns:
    The diagnostics and exit code.
````

## Content

Excerpt of `src/okfoo/cache.py` (captured at generation).

```python
"""Coarse validation cache.

Validation is CPU-bound and deterministic. For repeated runs over an unchanged
bundle (local watch loops, CI, pre-commit), the full diagnostic set can be
reused. The cache key covers the okfoo version, the manifest content, and the
size/mtime of every file under the targets, so any edit invalidates it.

This is intentionally a whole-run cache rather than a per-file cache: it is
simple, safe, and still removes the expensive parse/validate pass when nothing
changed.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from beartype import beartype

from okfoo import __version__
from okfoo.validate import Diagnostic, run_validate

CACHE_VERSION = 1
MAX_ENTRIES = 20


@beartype
def _file_fingerprint(path: Path) -> str:
    try:
        stat = path.stat()
    except OSError:
        return f"{path.as_posix()}:-"
    return f"{path.as_posix()}:{stat.st_size}:{stat.st_mtime_ns}"


@beartype
def cache_key(manifest_path: Path, targets: list[Path]) -> str:
    """Compute a deterministic key for a validation run.

    Args:
        manifest_path: Manifest file.
        targets: Files or directories to validate.

    Returns:
        A hex digest covering the okfoo version, manifest content, and the
        size/mtime of every file under the targets.
    """
    digest = hashlib.sha256()
    digest.update(f"v{CACHE_VERSION}\0okfoo/{__version__}\0".encode())
    try:
        manifest_bytes = manifest_path.read_bytes()
    except OSError:
        manifest_bytes = b""
    digest.update(hashlib.sha256(manifest_bytes).digest())
    for target in targets:
        resolved = target.resolve()
        if resolved.is_file():
            digest.update(_file_fingerprint(resolved).encode())
            continue
        if not resolved.is_dir():
            digest.update(f"{resolved.as_posix()}:-".encode())
            continue
        for path in sorted(resolved.rglob("*")):
            if path.is_file() and not any(
                part.startswith(".") for part in path.relative_to(resolved).parts
            ):
                digest.update(_file_fingerprint(path).encode())
    return digest.hexdigest()


@beartype
def _default_path(manifest_path: Path) -> Path:
    return manifest_path.resolve().parent / ".okfoo" / "validation-cache.json"


class ValidationCache:
    """A small LRU-ish JSON cache of validation results."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self._entries: dict[str, dict[str, Any]] = {}
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            payload = {}
        if isinstance(payload, dict) and payload.get("version") == CACHE_VERSION:
            entries = payload.get("entries")
            if isinstance(entries, dict):
                self._entries = {
                    str(key): value
                    for key, value in entries.items()
                    if isinstance(value, dict)
                }

    @beartype
    def get(self, key: str) -> tuple[list[Diagnostic], int] | None:
        entry = self._entries.get(key)
        if not isinstance(entry, dict):
            return None
        raw = entry.get("diagnostics")
        if not isinstance(raw, list):
            return None
        diagnostics: list[Diagnostic] = []
        for item in raw:
            if not isinstance(item, dict):
                continue
            try:
                diagnostics.append(Diagnostic(**item))
            except TypeError:
                return None
        code = entry.get("code")
        if not isinstance(code, int):
            return None
        return diagnostics, code

    @beartype
    def put(
        self,
        key: str,
        *,
        diagnostics: list[Diagnostic],
        code: int,
        manifest: Path,
        targets: list[Path],
    ) -> None:
        self._entries[key] = {
            "created_at": datetime.now(UTC).replace(microsecond=0).isoformat(),
            "manifest": str(manifest),
            "targets": [str(target) for target in targets],
            "code": code,
            "diagnostics": [
                dataclasses.asdict(diagnostic) for diagnostic in diagnostics
            ],
        }
        if len(self._entries) > MAX_ENTRIES:
            oldest = sorted(
                self._entries.items(),
                key=lambda item: str(item[1].get("created_at", "")),
            )
            for stale_key, _ in oldest[: len(self._entries) - MAX_ENTRIES]:
                self._entries.pop(stale_key, None)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"version": CACHE_VERSION, "entries": self._entries}
        tmp = self.path.with_name(self.path.name + ".tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        tmp.replace(self.path)


@beartype
def run_validate_cached(
    manifest_path: Path,
    targets: list[Path],
    *,
    cache_path: Path | None = None,
    use_cache: bool = True,
    vault_index: dict[str, list[str]] | None = None,
) -> tuple[list[Diagnostic], int]:
    """Run validation, reusing a cached result when the inputs are unchanged.

    Args:
        manifest_path: Manifest file.
        targets: Files or directories to validate.
        cache_path: Cache location (default: ``<manifest dir>/.okfoo/
            validation-cache.json``).
        use_cache: Set False to bypass read and write.
        vault_index: Optional vault union index (disables caching when set).

    Returns:
        The diagnostics and exit code.
    """
    if not use_cache or vault_index is not None:
        return run_validate(manifest_path, targets, vault_index=vault_index)

    path = cache_path or _default_path(manifest_path)
    cache = ValidationCache(path)
    key = cache_key(manifest_path, targets)
    cached = cache.get(key)
    if cached is not None:
        return cached
    diagnostics, code = run_validate(manifest_path, targets)
    cache.put(
        key,
        diagnostics=diagnostics,
        code=code,
        manifest=manifest_path,
        targets=targets,
    )
    return diagnostics, code


__all__ = [
    "CACHE_VERSION",
    "ValidationCache",
    "cache_key",
    "run_validate_cached",
]
```
