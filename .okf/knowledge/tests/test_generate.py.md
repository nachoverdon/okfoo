---
type: Source
title: test_generate.py
description: Source file tests/test_generate.py (python).
resource: /tests/test_generate.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:10:16+00:00'
sources:
- id: source
  resource: /tests/test_generate.py
  title: tests/test_generate.py
  last_modified: '2026-12-09T22:10:16+00:00'
x-okfoo-source-hash: 5b165f3595cd9baea7c9d9397d9253da8ad122731405f734ad6b298c1e913aed
okf_id: okf_385a6c4f079b09ed0e28cc1018934903
---

# Overview

Auto-generated concept for `tests/test_generate.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_generate.py` |
| Bytes | 7833 |
| Lines | 216 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_git` | 21 |
| function | `_init_repo` | 30 |
| function | `test_classify` | 36 |
| function | `test_extract_symbols_python` | 42 |
| function | `test_extract_symbols_go` | 54 |
| function | `test_generated_concept_includes_symbols` | 64 |
| function | `test_scan_files_respects_excludes` | 75 |
| function | `test_scan_files_skips_hidden_paths` | 85 |
| function | `test_generate_creates_concepts` | 94 |
| function | `test_generate_is_incremental_and_prunes` | 108 |
| function | `test_generate_is_idempotent` | 129 |
| function | `test_generate_is_idempotent_without_state` | 140 |
| function | `test_generate_preserves_okf_id` | 154 |
| function | `test_prune_orphans_only_touches_generated` | 177 |
| function | `test_git_hook_install_uninstall` | 193 |
| function | `test_pre_commit_hook_validates` | 202 |
| function | `test_git_head` | 210 |

## Content

Excerpt of `tests/test_generate.py` (captured at generation).

```python
"""Tests for Git-driven generation."""

from __future__ import annotations

import subprocess
from pathlib import Path

from okfoo.generate import (
    classify,
    extract_symbols,
    generate,
    git_head,
    install_hook,
    prune_orphans,
    scan_files,
    uninstall_hook,
)
from okfoo.parser import load_bundle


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


def test_classify() -> None:
    assert classify(Path("a.py")) == ("Source", "python")
    assert classify(Path("a.md")) == ("Document", "markdown")
    assert classify(Path("a.unknown")) == ("File", "unknown")


def test_extract_symbols_python(tmp_path: Path) -> None:
    path = tmp_path / "a.py"
    path.write_text(
        "def f():\n    pass\n\nclass C:\n    def m(self):\n        pass\n",
        encoding="utf-8",
    )
    symbols = extract_symbols(path)
    assert ("function", "f", 1) in symbols
    assert ("class", "C", 4) in symbols
    assert ("method", "C.m", 5) in symbols


def test_extract_symbols_go(tmp_path: Path) -> None:
    path = tmp_path / "a.go"
    path.write_text(
        "package a\n\nfunc Run() {}\n\ntype Config struct {}\n", encoding="utf-8"
    )
    symbols = extract_symbols(path)
    assert ("function", "Run", 3) in symbols
    assert ("struct", "Config", 5) in symbols


def test_generated_concept_includes_symbols(tmp_path: Path) -> None:
    _init_repo(tmp_path)
    (tmp_path / "app.py").write_text("def retry():\n    pass\n", encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "init")
    generate(tmp_path, output=Path(".okf/knowledge"))
    concept = load_bundle(tmp_path / ".okf" / "knowledge")[0]
    assert "## Symbols" in concept.body
    assert "`retry`" in concept.body


def test_scan_files_respects_excludes(tmp_path: Path) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "app.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "dep.js").write_text("var x;\n", encoding="utf-8")
    (tmp_path / "image.png").write_bytes(b"\x89PNG")
    sources, _ = scan_files(tmp_path)
    assert {s.relative.as_posix() for s in sources} == {"src/app.py"}


def test_scan_files_skips_hidden_paths(tmp_path: Path) -> None:
    (tmp_path / ".hidden.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / ".github").mkdir()
    (tmp_path / ".github" / "ci.yml").write_text("name: ci\n", encoding="utf-8")
    (tmp_path / "visible.py").write_text("y = 2\n", encoding="utf-8")
    sources, _ = scan_files(tmp_path)
    assert {s.relative.as_posix() for s in sources} == {"visible.py"}


def test_generate_creates_concepts(tmp_path: Path) -> None:
    _init_repo(tmp_path)
    (tmp_path / "app.py").write_text("def retry():\n    pass\n", encoding="utf-8")
    (tmp_path / "doc.md").write_text("# Doc\n\nCaching notes.\n", encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "init")

    report = generate(tmp_path, output=Path(".okf/knowledge"))
    assert len(report.written) == 2
    concepts = load_bundle(tmp_path / ".okf" / "knowledge")
    assert {c.title for c in concepts} == {"app.py", "doc.md"}
    assert any("retry" in c.body for c in concepts)


def test_generate_is_incremental_and_prunes(tmp_path: Path) -> None:
    _init_repo(tmp_path)
    (tmp_path / "a.py").write_text("x = 1\n", encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "init")
    generate(tmp_path, output=Path(".okf/knowledge"))

    (tmp_path / "b.py").write_text("y = 2\n", encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "add b")
    report = generate(tmp_path, output=Path(".okf/knowledge"))
    assert any(p.name == "b.py.md" for p in report.written)
    assert not any(p.name == "a.py.md" for p in report.written)
```
