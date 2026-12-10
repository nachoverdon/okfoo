---
type: Source
title: test_public_api.py
description: Source file tests/test_public_api.py (python).
resource: /tests/test_public_api.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T13:22:05+00:00'
sources:
- id: source
  resource: /tests/test_public_api.py
  title: tests/test_public_api.py
  last_modified: '2026-12-10T13:22:05+00:00'
x-okfoo-source-hash: e0e84a268edd0d33c43a1829703abc559f7f9eeb330efeed2cc4baa65ec9dbc3
---

# Overview

Auto-generated concept for `tests/test_public_api.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_public_api.py` |
| Bytes | 2205 |
| Lines | 70 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_discovered_modules` | 24 |
| function | `_actual_api` | 33 |
| function | `test_public_api_matches_snapshot` | 42 |
| function | `test_public_api_names_exist` | 51 |
| function | `test_stable_modules_are_documented` | 58 |
| function | `test_version_matches_pyproject` | 64 |
| function | `test_plugin_api_version_is_frozen` | 69 |

## API Documentation

````text
[module] test_public_api

Freeze the stable public API surface.

The snapshot in ``tests/data/public_api.json`` is intentional: adding,
renaming or removing a stable name must update the snapshot and
``docs/API.md`` in the same change.
````

## Content

Excerpt of `tests/test_public_api.py` (captured at generation).

```python
"""Freeze the stable public API surface.

The snapshot in ``tests/data/public_api.json`` is intentional: adding,
renaming or removing a stable name must update the snapshot and
``docs/API.md`` in the same change.
"""

from __future__ import annotations

import importlib
import json
import pkgutil
import tomllib
from collections.abc import Iterator
from pathlib import Path

import okfoo
from okfoo.plugins import PLUGIN_API_VERSION

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "tests" / "data" / "public_api.json"


def _discovered_modules() -> Iterator[tuple[str, object]]:
    yield "okfoo", okfoo
    for info in pkgutil.iter_modules(okfoo.__path__):
        if info.name.startswith("_"):
            continue
        name = f"okfoo.{info.name}"
        yield name, importlib.import_module(name)


def _actual_api() -> dict[str, list[str]]:
    actual: dict[str, list[str]] = {}
    for name, module in _discovered_modules():
        names = getattr(module, "__all__", None)
        if names:
            actual[name] = sorted(names)
    return actual


def test_public_api_matches_snapshot() -> None:
    expected = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    actual = _actual_api()
    assert actual == expected, (
        "The stable public API changed. Update docs/API.md and "
        "tests/data/public_api.json if the change is intentional."
    )


def test_public_api_names_exist() -> None:
    for module_name, names in _actual_api().items():
        module = importlib.import_module(module_name)
        missing = [name for name in names if not hasattr(module, name)]
        assert not missing, f"{module_name} exports missing names: {missing}"


def test_stable_modules_are_documented() -> None:
    docs = (ROOT / "docs" / "API.md").read_text(encoding="utf-8")
    for module_name in _actual_api():
        assert f"`{module_name}`" in docs, f"{module_name} is not in docs/API.md"


def test_version_matches_pyproject() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert okfoo.__version__ == project["project"]["version"]


def test_plugin_api_version_is_frozen() -> None:
    assert PLUGIN_API_VERSION == 1
```
