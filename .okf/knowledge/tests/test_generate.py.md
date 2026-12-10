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
  at: '2026-12-10T13:30:37+00:00'
sources:
- id: source
  resource: /tests/test_generate.py
  title: tests/test_generate.py
  last_modified: '2026-12-10T13:30:37+00:00'
x-okfoo-source-hash: ab51090fb846c55e28e1e400c6b6473a21f8bf303bd046038b6deb887684689e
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
| Bytes | 21420 |
| Lines | 626 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_git` | 30 |
| function | `_init_repo` | 39 |
| function | `test_classify` | 45 |
| function | `test_extract_symbols_python` | 51 |
| function | `test_extract_symbols_go` | 63 |
| function | `test_extract_documentation_python` | 73 |
| function | `test_extract_documentation_go` | 94 |
| function | `test_extract_documentation_jsdoc` | 107 |
| function | `test_extract_documentation_javadoc` | 119 |
| function | `test_extract_documentation_rust` | 131 |
| function | `test_extract_api_symbols_matches_docs_and_skips_private` | 143 |
| function | `test_extract_api_symbols_non_python` | 169 |
| function | `test_render_api_concept_has_documentation_and_provenance` | 197 |
| function | `test_api_concept_path_is_deterministic` | 235 |
| function | `test_generate_api_concepts_for_large_files` | 249 |
| function | `test_generate_api_concepts_respects_threshold` | 280 |
| function | `test_generate_prunes_stale_api_concepts` | 295 |
| function | `test_generate_api_concepts_can_be_disabled` | 328 |
| function | `test_generated_concept_includes_documentation` | 349 |
| function | `test_generated_concept_includes_symbols` | 365 |
| function | `test_scan_files_respects_excludes` | 376 |
| function | `test_scan_files_skips_hidden_paths` | 388 |
| function | `test_scan_files_parallel_matches_sequential` | 397 |
| function | `test_generate_parallel_matches_sequential` | 409 |
| function | `test_generate_to_external_output` | 456 |
| function | `test_generate_creates_concepts` | 473 |
| function | `test_generate_is_incremental_and_prunes` | 487 |
| function | `test_generate_is_idempotent` | 508 |
| function | `test_generate_is_idempotent_without_state` | 519 |
| function | `test_generate_preserves_okf_id` | 533 |
| function | `test_prune_orphans_only_touches_generated` | 556 |
| function | `test_prune_orphans_keeps_api_concepts_with_live_source` | 572 |
| function | `test_prune_orphans_removes_api_concepts_with_missing_source` | 587 |
| function | `test_git_hook_install_uninstall` | 603 |
| function | `test_pre_commit_hook_validates` | 612 |
| function | `test_git_head` | 620 |

## API Documentation

````text
[module] test_generate

Tests for Git-driven generation.

[function] test_generate_is_idempotent_without_state

A fresh clone has no state.json but still has the committed concepts.
````

## Content

Excerpt of `tests/test_generate.py` (captured at generation).

```python
"""Tests for Git-driven generation."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path, PurePosixPath

from okfoo.generate import (
    DEFAULT_EXCLUDES,
    ApiSymbol,
    DocComment,
    SourceFile,
    api_concept_path_for,
    classify,
    extract_api_symbols,
    extract_documentation,
    extract_symbols,
    generate,
    git_head,
    install_hook,
    prune_orphans,
    render_api_concept,
    scan_files,
    uninstall_hook,
)
from okfoo.parser import load_bundle, parse_concept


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


def test_extract_documentation_python(tmp_path: Path) -> None:
    path = tmp_path / "a.py"
    path.write_text(
        '"""Module docs."""\n\n'
        "def f():\n"
        '    """Function docs."""\n'
        "    pass\n\n"
        "class C:\n"
        '    """Class docs."""\n\n'
        "    def m(self):\n"
        '        """Method docs."""\n',
        encoding="utf-8",
    )
    docs = extract_documentation(path)
    by_name = {(doc.kind, doc.name): doc.text for doc in docs}
    assert by_name[("module", "a")] == "Module docs."
    assert by_name[("function", "f")] == "Function docs."
    assert by_name[("class", "C")] == "Class docs."
    assert by_name[("method", "C.m")] == "Method docs."


def test_extract_documentation_go(tmp_path: Path) -> None:
    path = tmp_path / "a.go"
    path.write_text(
        "package a\n\n// Run does the work.\n// It is exported.\nfunc Run() {}\n",
        encoding="utf-8",
    )
    docs = extract_documentation(path)
    assert len(docs) == 1
    assert docs[0].kind == "function"
    assert docs[0].name == "Run"
    assert "does the work" in docs[0].text


def test_extract_documentation_jsdoc(tmp_path: Path) -> None:
    path = tmp_path / "a.ts"
    path.write_text(
        "/** Adds two numbers. */\nexport function add(a: number, b: number) {}\n",
        encoding="utf-8",
    )
    docs = extract_documentation(path)
    assert len(docs) == 1
    assert docs[0].name == "add"
    assert "Adds two numbers" in docs[0].text


def test_extract_documentation_javadoc(tmp_path: Path) -> None:
    path = tmp_path / "Widget.java"
    path.write_text(
        "/** A widget. */\npublic class Widget {\n    /** Runs it. */\n    public void run() {}\n}\n",
        encoding="utf-8",
    )
    docs = extract_documentation(path)
    names = {doc.name for doc in docs}
    assert "Widget" in names
    assert "run" in names


def test_extract_documentation_rust(tmp_path: Path) -> None:
    path = tmp_path / "a.rs"
    path.write_text(
        "/// Runs the work.\n/// Returns nothing.\npub fn run() {}\n", encoding="utf-8"
    )
    docs = extract_documentation(path)
    assert len(docs) == 1
    assert docs[0].kind == "fn"
    assert docs[0].name == "run"
    assert "Runs the work" in docs[0].text


def test_extract_api_symbols_matches_docs_and_skips_private(tmp_path: Path) -> None:
    path = tmp_path / "app.py"
    path.write_text(
        '"""Module docs."""\n\n'
        "def retry():\n"
        '    """Retry with backoff."""\n'
        "    pass\n\n"
        "def _internal():\n"
        '    """Private helper."""\n'
        "    pass\n\n"
        "class Client:\n"
        '    """Client docs."""\n\n'
        "    def send(self):\n"
        '        """Send a request."""\n',
        encoding="utf-8",
    )
    symbols = extract_api_symbols(path)
    by_name = {symbol.name: symbol for symbol in symbols}
    assert "retry" in by_name
    assert "Client" in by_name
    assert "Client.send" in by_name
    assert "_internal" not in by_name
    assert by_name["retry"].documentation is not None
    assert "backoff" in by_name["retry"].documentation.text


def test_extract_api_symbols_non_python(tmp_path: Path) -> None:
    go = tmp_path / "a.go"
    go.write_text(
        "package a\n\n// Run does the work.\nfunc Run() {}\n\n"
        "// Config holds settings.\ntype Config struct{}\n",
        encoding="utf-8",
    )
    go_symbols = {symbol.name: symbol for symbol in extract_api_symbols(go)}
    assert go_symbols["Run"].documentation is not None
    assert "does the work" in go_symbols["Run"].documentation.text
    assert go_symbols["Config"].documentation is not None

    java = tmp_path / "Widget.java"
    java.write_text(
        "/** A widget. */\npublic class Widget {\n"
        "    /** Runs it. */\n    public void run() {}\n}\n",
        encoding="utf-8",
    )
    java_symbols = {symbol.name: symbol for symbol in extract_api_symbols(java)}
    assert java_symbols["Widget"].documentation is not None
    assert java_symbols["run"].documentation is not None

    rust = tmp_path / "a.rs"
    rust.write_text("/// Runs it.\npub fn run() {}\n", encoding="utf-8")
    rust_symbols = {symbol.name: symbol for symbol in extract_api_symbols(rust)}
    assert rust_symbols["run"].documentation is not None


def test_render_api_concept_has_documentation_and_provenance(tmp_path: Path) -> None:
    path = tmp_path / "app.py"
    path.write_text("def retry():\n    pass\n", encoding="utf-8")
    source = SourceFile(
        path=path,
        relative=PurePosixPath("pkg/app.py"),
        concept_type="Source",
        language="python",
        size=path.stat().st_size,
        lines=2,
    )
    symbol = ApiSymbol(
        "function",
        "retry",
        1,
        DocComment("function", "retry", 1, "Retry with backoff."),
    )
    content = render_api_concept(
        source,
        symbol,
        generated_at="2026-01-01T00:00:00+00:00",
        snippet="def retry():\n    pass",
        source_hash="abc123",
    )
    concept_path = tmp_path / "api.md"
    concept_path.write_text(content, encoding="utf-8")
    concept = parse_concept(concept_path, root=tmp_path)
    assert concept is not None
    assert concept.type == "API"
    assert concept.title == "retry"
    assert concept.resource == "/pkg/app.py#retry"
    assert "Retry with backoff." in concept.body
    assert "def retry" in concept.body
    assert concept.frontmatter["x-okfoo-api-source"] == "pkg/app.py"
    assert concept.frontmatter["x-okfoo-api-symbol"] == "retry"
    assert "okf_id" not in concept.frontmatter


def test_api_concept_path_is_deterministic() -> None:
    source = SourceFile(
        path=Path("app.py"),
        relative=PurePosixPath("pkg/app.py"),
        concept_type="Source",
        language="python",
        size=1,
        lines=1,
    )
    symbol = ApiSymbol("function", "Retry.Now", 3)
    path = api_concept_path_for(Path("out"), source, symbol)
    assert path == Path("out/api/pkg/app.py--0003-retry-now.md")


def test_generate_api_concepts_for_large_files(tmp_path: Path) -> None:
    _init_repo(tmp_path)
    (tmp_path / "app.py").write_text(
        '"""App module."""\n\n'
        "def retry():\n"
        '    """Retry with backoff."""\n'
        "    pass\n\n"
        "def _internal():\n"
        "    pass\n",
        encoding="utf-8",
    )
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "init")

    report = generate(
        tmp_path,
        output=Path(".okf/knowledge"),
        api_concepts=True,
        api_min_lines=1,
    )
    api_files = [p for p in report.written if "/api/" in p.as_posix()]
    assert len(api_files) == 1
    concepts = load_bundle(tmp_path / ".okf" / "knowledge")
    api = [c for c in concepts if c.type == "API"]
    assert [c.title for c in api] == ["retry"]
    assert "Retry with backoff." in api[0].body

    state = (tmp_path / ".okf" / "state.json").read_text(encoding="utf-8")
    assert "api" in state


def test_generate_api_concepts_respects_threshold(tmp_path: Path) -> None:
    _init_repo(tmp_path)
    (tmp_path / "app.py").write_text("def retry():\n    pass\n", encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "init")

    report = generate(
        tmp_path,
        output=Path(".okf/knowledge"),
        api_concepts=True,
        api_min_lines=100,
    )
    assert not [p for p in report.written if "/api/" in p.as_posix()]


def test_generate_prunes_stale_api_concepts(tmp_path: Path) -> None:
    _init_repo(tmp_path)
    source = tmp_path / "app.py"
    source.write_text(
        "def first():\n    pass\n\ndef second():\n    pass\n",
        encoding="utf-8",
    )
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "init")
    generate(
        tmp_path,
        output=Path(".okf/knowledge"),
        api_concepts=True,
        api_min_lines=1,
    )
    first_api = list((tmp_path / ".okf" / "knowledge" / "api").rglob("*.md"))
    assert len(first_api) == 2

    source.write_text("def first():\n    pass\n", encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "remove second")
    report = generate(
        tmp_path,
        output=Path(".okf/knowledge"),
        api_concepts=True,
        api_min_lines=1,
    )
    assert any("second" in p.name for p in report.pruned)
    remaining = list((tmp_path / ".okf" / "knowledge" / "api").rglob("*.md"))
    assert len(remaining) == 1
    assert "first" in remaining[0].name


def test_generate_api_concepts_can_be_disabled(tmp_path: Path) -> None:
    _init_repo(tmp_path)
    (tmp_path / "app.py").write_text("def retry():\n    pass\n", encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "init")
    generate(
        tmp_path,
        output=Path(".okf/knowledge"),
        api_concepts=True,
        api_min_lines=1,
    )
    report = generate(
        tmp_path,
        output=Path(".okf/knowledge"),
        api_concepts=False,
        api_min_lines=1,
    )
    assert report.pruned
    assert not list((tmp_path / ".okf" / "knowledge" / "api").rglob("*.md"))


def test_generated_concept_includes_documentation(tmp_path: Path) -> None:
    _init_repo(tmp_path)
    (tmp_path / "app.py").write_text(
        '"""Application module."""\n\n'
        "def retry():\n"
        '    """Retry with exponential backoff."""\n',
        encoding="utf-8",
    )
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "init")
    generate(tmp_path, output=Path(".okf/knowledge"))
    concept = load_bundle(tmp_path / ".okf" / "knowledge")[0]
    assert "## API Documentation" in concept.body
    assert "Retry with exponential backoff." in concept.body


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
    (tmp_path / "site").mkdir()
    (tmp_path / "site" / "index.html").write_text("<html></html>\n", encoding="utf-8")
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


def test_scan_files_parallel_matches_sequential(tmp_path: Path) -> None:
    for index in range(20):
        (tmp_path / f"file{index}.py").write_text(
            f"def f{index}():\n    return {index}\n", encoding="utf-8"
        )
    sequential, _ = scan_files(tmp_path, jobs=1)
    parallel, _ = scan_files(tmp_path, jobs=4)
    assert [(s.relative.as_posix(), s.content_hash) for s in sequential] == [
        (s.relative.as_posix(), s.content_hash) for s in parallel
    ]


def test_generate_parallel_matches_sequential(tmp_path: Path, monkeypatch) -> None:
    from datetime import UTC
    from datetime import datetime as real_datetime

    class FrozenDatetime(real_datetime):
        @classmethod
        def now(cls, tz=None):
            return real_datetime(2026, 1, 1, tzinfo=UTC)

    monkeypatch.setattr("okfoo.generate.datetime", FrozenDatetime)
    _init_repo(tmp_path)
    for index in range(10):
        (tmp_path / f"f{index}.py").write_text(
            f"def f{index}():\n    return {index}\n", encoding="utf-8"
        )
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "init")

    sequential_output = tmp_path / "seq"
    parallel_output = tmp_path / "par"
    excludes = (*DEFAULT_EXCLUDES, "seq", "par")
    generate(
        tmp_path,
        output=sequential_output,
        incremental=False,
        jobs=1,
        excludes=excludes,
    )
    generate(
        tmp_path,
        output=parallel_output,
        incremental=False,
        jobs=4,
        excludes=excludes,
    )

    seq_files = {
        p.relative_to(sequential_output): p.read_text(encoding="utf-8")
        for p in sequential_output.rglob("*.md")
    }
    par_files = {
        p.relative_to(parallel_output): p.read_text(encoding="utf-8")
        for p in parallel_output.rglob("*.md")
    }
    assert seq_files == par_files


def test_generate_to_external_output(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    _init_repo(repo)
    (repo / "app.py").write_text("x = 1\n", encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "init")

    output = tmp_path / "bundle"
    report = generate(repo, output=output, incremental=False, jobs=2)
    assert (output / "app.py.md").exists()
    assert report.written
    state = json.loads((repo / ".okf" / "state.json").read_text(encoding="utf-8"))
    concepts = {Path(record["concept"]) for record in state["files"].values()}
    assert (output / "app.py.md").resolve() in concepts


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
