---
type: Source
title: test_generate_filters.py
description: Source file tests/test_generate_filters.py (python).
resource: /tests/test_generate_filters.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T14:49:06+00:00'
sources:
- id: source
  resource: /tests/test_generate_filters.py
  title: tests/test_generate_filters.py
  last_modified: '2026-12-10T14:49:06+00:00'
x-okfoo-source-hash: 59ce89e90ff480cce86b8a99a534b6667f7e2c3afb04643d51d2e86405e6e427
---

# Overview

Auto-generated concept for `tests/test_generate_filters.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_generate_filters.py` |
| Bytes | 4749 |
| Lines | 131 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_git` | 13 |
| function | `_init_repo` | 22 |
| function | `_names` | 28 |
| function | `test_scan_files_honors_gitignore` | 33 |
| function | `test_scan_files_can_disable_gitignore` | 50 |
| function | `test_include_overrides_gitignore_and_exclude` | 62 |
| function | `test_exclude_path_matches_descendants` | 80 |
| function | `test_glob_exclude_matches_nested_files` | 97 |
| function | `test_manifest_excludes_are_used_for_sync` | 106 |
| function | `test_fingerprint_ignores_gitignored_changes` | 121 |

## API Documentation

````text
[module] test_generate_filters

Filtering tests: gitignore, exclude/include patterns and manifest excludes.
````

## Content

Excerpt of `tests/test_generate_filters.py` (captured at generation).

```python
"""Filtering tests: gitignore, exclude/include patterns and manifest excludes."""

from __future__ import annotations

import subprocess
from pathlib import Path

from okfoo.cli import _manifest_sync_excludes
from okfoo.generate import DEFAULT_EXCLUDES, scan_files
from okfoo.watch import fingerprint


def _git(repo: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
    )


def _init_repo(path: Path) -> None:
    _git(path, "init", "-q")
    _git(path, "config", "user.name", "test")
    _git(path, "config", "user.email", "test@example.com")


def _names(repo: Path, **kwargs) -> set[str]:
    sources, _ = scan_files(repo, **kwargs)
    return {source.relative.as_posix() for source in sources}


def test_scan_files_honors_gitignore(tmp_path: Path) -> None:
    _init_repo(tmp_path)
    (tmp_path / ".gitignore").write_text("ignored/\n*.log\n", encoding="utf-8")
    (tmp_path / "tracked.py").write_text("x = 1\n", encoding="utf-8")
    _git(tmp_path, "add", ".gitignore", "tracked.py")
    _git(tmp_path, "commit", "-qm", "init")

    (tmp_path / "ignored").mkdir()
    (tmp_path / "ignored" / "hidden.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "app.log").write_text("noise\n", encoding="utf-8")

    names = _names(tmp_path)
    assert "tracked.py" in names
    assert "ignored/hidden.py" not in names
    assert "app.log" not in names


def test_scan_files_can_disable_gitignore(tmp_path: Path) -> None:
    _init_repo(tmp_path)
    (tmp_path / ".gitignore").write_text("ignored/\n", encoding="utf-8")
    _git(tmp_path, "add", ".gitignore")
    _git(tmp_path, "commit", "-qm", "init")
    (tmp_path / "ignored").mkdir()
    (tmp_path / "ignored" / "note.py").write_text("x = 1\n", encoding="utf-8")

    assert "ignored/note.py" not in _names(tmp_path)
    assert "ignored/note.py" in _names(tmp_path, use_gitignore=False)


def test_include_overrides_gitignore_and_exclude(tmp_path: Path) -> None:
    _init_repo(tmp_path)
    (tmp_path / ".gitignore").write_text("vendor/\n", encoding="utf-8")
    _git(tmp_path, "add", ".gitignore")
    _git(tmp_path, "commit", "-qm", "init")
    (tmp_path / "vendor").mkdir()
    (tmp_path / "vendor" / "keep.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "vendor" / "other.py").write_text("x = 1\n", encoding="utf-8")

    names = _names(
        tmp_path,
        excludes=(*DEFAULT_EXCLUDES, "vendor"),
        includes=("vendor/keep.py",),
    )
    assert "vendor/keep.py" in names
    assert "vendor/other.py" not in names


def test_exclude_path_matches_descendants(tmp_path: Path) -> None:
    (tmp_path / "vendor" / "submodule").mkdir(parents=True)
    (tmp_path / "vendor" / "submodule2").mkdir()
    (tmp_path / "vendor" / "submodule" / "one.py").write_text("x\n", encoding="utf-8")
    (tmp_path / "vendor" / "submodule2" / "two.py").write_text("x\n", encoding="utf-8")

    assert "vendor/submodule/one.py" not in _names(
        tmp_path, excludes=("vendor/submodule",)
    )
    assert "vendor/submodule/one.py" not in _names(
        tmp_path, excludes=("vendor/submodule/",)
    )
    assert "vendor/submodule2/two.py" in _names(
        tmp_path, excludes=("vendor/submodule",)
    )


def test_glob_exclude_matches_nested_files(tmp_path: Path) -> None:
    (tmp_path / "nested").mkdir()
    (tmp_path / "nested" / "scratch.tmp").write_text("x\n", encoding="utf-8")
    (tmp_path / "keep.py").write_text("x\n", encoding="utf-8")
    names = _names(tmp_path, excludes=("**/*.tmp",))
    assert "keep.py" in names
    assert "nested/scratch.tmp" not in names


def test_manifest_excludes_are_used_for_sync(tmp_path: Path) -> None:
    (tmp_path / "okf-base.yaml").write_text(
        'okf_version: "0.3"\n'
        "base:\n"
        "  name: Test\n"
        "  roots:\n"
        '    - path: "."\n'
        '      exclude_patterns: ["vendor/**", "*.tmp"]\n'
        "  reserved_files: {index: index.md, log: log.md}\n"
        "  link_resolution: {scope: base, external_refs: []}\n",
        encoding="utf-8",
    )
    assert _manifest_sync_excludes(tmp_path) == ("vendor/**", "*.tmp")


def test_fingerprint_ignores_gitignored_changes(tmp_path: Path) -> None:
    _init_repo(tmp_path)
    (tmp_path / ".gitignore").write_text("ignored.txt\n", encoding="utf-8")
    (tmp_path / "tracked.txt").write_text("one\n", encoding="utf-8")
    _git(tmp_path, "add", ".gitignore", "tracked.txt")
    _git(tmp_path, "commit", "-qm", "init")
    before = fingerprint(tmp_path)

    (tmp_path / "ignored.txt").write_text("changed\n", encoding="utf-8")
    assert fingerprint(tmp_path) == before
    assert fingerprint(tmp_path, use_gitignore=False) != before
```
