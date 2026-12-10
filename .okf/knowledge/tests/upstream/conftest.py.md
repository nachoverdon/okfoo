---
type: Source
title: conftest.py
description: Source file tests/upstream/conftest.py (python).
resource: /tests/upstream/conftest.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /tests/upstream/conftest.py
  title: tests/upstream/conftest.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: 7b06d709cc94ea4b5aad7612480a2611cc87b67720d48eac7fe80f18958a21c5
okf_id: okf_34b62d9998c6a5136ee9a8f684f49813
---

# Overview

Auto-generated concept for `tests/upstream/conftest.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/upstream/conftest.py` |
| Bytes | 3214 |
| Lines | 104 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_base_manifest_dict` | 13 |
| function | `make_md` | 25 |
| function | `minimal_manifest` | 37 |
| function | `profile_manifest` | 48 |
| function | `hygiene_manifest` | 75 |

## API Documentation

````text
[module] conftest

Shared fixtures for the okfoo test suite.

[function] make_md

Create a .md file at the given path with the given content.

[function] minimal_manifest

Minimal manifest (base only) + root directory.

[function] profile_manifest

Manifest with profile: Decision + JournalEntry.

[function] hygiene_manifest

Manifest with profile + full hygiene set to warn.
````

## Content

Excerpt of `tests/upstream/conftest.py` (captured at generation).

```python
"""Shared fixtures for the okfoo test suite."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
import yaml


def _base_manifest_dict(root: Path) -> dict[str, Any]:
    return {
        "okf_version": "0.1",
        "base": {
            "name": "test-base",
            "roots": [{"path": root.as_posix()}],
            "reserved_files": {"index": "index.md", "log": "log.md"},
        },
    }


@pytest.fixture
def make_md() -> Callable[[Path, str], Path]:
    """Create a .md file at the given path with the given content."""

    def _make(path: Path, content: str) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    return _make


@pytest.fixture
def minimal_manifest(tmp_path: Path) -> tuple[Path, Path]:
    """Minimal manifest (base only) + root directory."""
    root = tmp_path / "root"
    root.mkdir()
    manifest_path = tmp_path / "manifest.yaml"
    data = _base_manifest_dict(root)
    manifest_path.write_text(yaml.dump(data, allow_unicode=True), encoding="utf-8")
    return manifest_path, root


@pytest.fixture
def profile_manifest(tmp_path: Path) -> tuple[Path, Path]:
    """Manifest with profile: Decision + JournalEntry."""
    root = tmp_path / "root"
    root.mkdir()
    manifest_path = tmp_path / "manifest.yaml"
    data = _base_manifest_dict(root)
    data["profile"] = {
        "date_fields": ["created", "updated"],
        "types": {
            "Decision": {
                "required": ["type", "statut", "created"],
                "optional": ["updated", "tags"],
                "statut_values": ["Accepté", "Proposé", "Déprécié"],
                "aliases": ["adr", "ADR"],
            },
            "JournalEntry": {
                "required": ["type", "created"],
                "optional": ["updated", "tags"],
                "aliases": [],
            },
        },
    }
    manifest_path.write_text(yaml.dump(data, allow_unicode=True), encoding="utf-8")
    return manifest_path, root


@pytest.fixture
def hygiene_manifest(tmp_path: Path) -> tuple[Path, Path]:
    """Manifest with profile + full hygiene set to warn."""
    root = tmp_path / "root"
    root.mkdir()
    manifest_path = tmp_path / "manifest.yaml"
    data = _base_manifest_dict(root)
    data["profile"] = {
        "date_fields": ["created", "updated"],
        "types": {
            "Decision": {
                "required": ["type", "statut", "created"],
                "optional": ["updated", "tags"],
                "statut_values": ["Accepté", "Proposé", "Déprécié"],
                "aliases": ["adr", "ADR"],
            },
            "JournalEntry": {
                "required": ["type", "created"],
                "optional": ["updated", "tags"],
                "aliases": [],
            },
        },
    }
    data["hygiene"] = {
        "broken_links": "warn",
        "split_candidates": "warn",
        "reserved_files": "warn",
        "unknown_fields": "warn",
    }
    manifest_path.write_text(yaml.dump(data, allow_unicode=True), encoding="utf-8")
    return manifest_path, root
```
