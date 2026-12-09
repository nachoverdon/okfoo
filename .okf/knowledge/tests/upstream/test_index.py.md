---
type: Source
title: test_index.py
description: Source file tests/upstream/test_index.py (python).
resource: /tests/upstream/test_index.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /tests/upstream/test_index.py
  title: tests/upstream/test_index.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: 951f10d8fa234aca4b69d20d212aa25c3df2c0388365c9fdb8c1c24699d5bfe1
okf_id: okf_e69ae5403da3ffe9646b8cab305cc6fe
---

# Overview

Auto-generated concept for `tests/upstream/test_index.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/upstream/test_index.py` |
| Bytes | 17182 |
| Lines | 460 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `TestBuildIndexContent` | 20 |
| method | `TestBuildIndexContent.test_title_from_frontmatter` | 21 |
| method | `TestBuildIndexContent.test_filename_fallback_when_no_title` | 26 |
| method | `TestBuildIndexContent.test_description_present` | 31 |
| method | `TestBuildIndexContent.test_description_absent_no_orphan_dash` | 38 |
| method | `TestBuildIndexContent.test_deterministic_sort_subdirs_then_files` | 43 |
| method | `TestBuildIndexContent.test_empty_directory_yields_empty_content` | 58 |
| class | `TestGenerateIndexes` | 67 |
| method | `TestGenerateIndexes.test_one_index_per_directory` | 68 |
| method | `TestGenerateIndexes.test_non_utf8_file_falls_back_to_filename` | 85 |
| method | `TestGenerateIndexes.test_respects_exclude_patterns` | 97 |
| method | `TestGenerateIndexes.test_respects_exclude_patterns_single_file` | 137 |
| method | `TestGenerateIndexes.test_ignores_reserved_index_and_log` | 153 |
| class | `TestGeneratedIndexesAreR001Conformant` | 177 |
| method | `TestGeneratedIndexesAreR001Conformant.test_validate_raises_no_r001` | 178 |
| class | `TestIdempotence` | 201 |
| method | `TestIdempotence.test_generate_twice_is_identical` | 202 |
| class | `TestCmdIndex` | 223 |
| method | `TestCmdIndex.test_dry_run_writes_nothing` | 224 |
| method | `TestCmdIndex.test_apply_writes_then_second_apply_writes_nothing` | 237 |
| method | `TestCmdIndex.test_no_manifest_no_vault_exit_2` | 260 |
| method | `TestCmdIndex.test_bad_manifest_exit_2` | 265 |
| method | `TestCmdIndex.test_vault_json_mode_applies_each_bundle` | 272 |
| method | `TestCmdIndex.test_vault_json_skips_bundle_with_bad_manifest` | 316 |
| function | `_versioned_manifest` | 349 |
| class | `TestRootIndexFrontmatterKept` | 376 |
| method | `TestRootIndexFrontmatterKept.test_root_header_kept_verbatim` | 377 |
| method | `TestRootIndexFrontmatterKept.test_okf_version_header_kept_on_02` | 386 |
| method | `TestRootIndexFrontmatterKept.test_subfolder_header_not_kept` | 396 |
| method | `TestRootIndexFrontmatterKept.test_apply_keeps_header_and_is_stable` | 410 |
| method | `TestRootIndexFrontmatterKept.test_kept_header_passes_r001_on_03` | 428 |
| class | `TestIndexDotPaths` | 441 |
| method | `TestIndexDotPaths._bundle` | 442 |
| method | `TestIndexDotPaths.test_dot_paths_not_indexed_on_03` | 450 |
| method | `TestIndexDotPaths.test_dot_paths_indexed_on_02` | 456 |

## Content

Excerpt of `tests/upstream/test_index.py` (captured at generation).

```python
"""Tests for OKF §6 index.md generation."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest

from okfoo.cli import _cmd_index, build_parser
from okfoo.index import IndexEntry, build_index_content, generate_indexes
from okfoo.manifest import load_manifest
from okfoo.validate import run_validate

# ---------------------------------------------------------------------------
# build_index_content
# ---------------------------------------------------------------------------


class TestBuildIndexContent:
    def test_title_from_frontmatter(self, tmp_path: Path) -> None:
        entries = [IndexEntry(filename="a.md", title="My Title", description=None)]
        content = build_index_content(tmp_path, entries, [])
        assert content == "- [My Title](a.md)\n"

    def test_filename_fallback_when_no_title(self, tmp_path: Path) -> None:
        entries = [IndexEntry(filename="my-file.md", title="my-file", description=None)]
        content = build_index_content(tmp_path, entries, [])
        assert content == "- [my-file](my-file.md)\n"

    def test_description_present(self, tmp_path: Path) -> None:
        entries = [
            IndexEntry(filename="a.md", title="A", description="Some description")
        ]
        content = build_index_content(tmp_path, entries, [])
        assert content == "- [A](a.md) — Some description\n"

    def test_description_absent_no_orphan_dash(self, tmp_path: Path) -> None:
        entries = [IndexEntry(filename="a.md", title="A", description=None)]
        content = build_index_content(tmp_path, entries, [])
        assert "—" not in content

    def test_deterministic_sort_subdirs_then_files(self, tmp_path: Path) -> None:
        entries = [
            IndexEntry(filename="Zebra.md", title="Zebra", description=None),
            IndexEntry(filename="apple.md", title="Apple", description=None),
        ]
        subdirs = ["Charlie", "bravo"]
        content = build_index_content(tmp_path, entries, subdirs)
        lines = content.splitlines()
        assert lines == [
            "- [bravo/](bravo/index.md)",
            "- [Charlie/](Charlie/index.md)",
            "- [Apple](apple.md)",
            "- [Zebra](Zebra.md)",
        ]

    def test_empty_directory_yields_empty_content(self, tmp_path: Path) -> None:
        assert build_index_content(tmp_path, [], []) == ""


# ---------------------------------------------------------------------------
# generate_indexes
# ---------------------------------------------------------------------------


class TestGenerateIndexes:
    def test_one_index_per_directory(
        self,
        minimal_manifest: tuple[Path, Path],
        make_md: Callable[[Path, str], Path],
    ) -> None:
        manifest_path, root = minimal_manifest
        make_md(root / "a.md", "---\ntype: Reference\ntitle: A\n---\n")
        make_md(root / "sub" / "b.md", "---\ntype: Reference\ntitle: B\n---\n")
        manifest = load_manifest(manifest_path)

        indexes = generate_indexes(manifest)

        assert root / "index.md" in indexes
        assert root / "sub" / "index.md" in indexes
        assert "[sub/](sub/index.md)" in indexes[root / "index.md"]
        assert "[B](b.md)" in indexes[root / "sub" / "index.md"]

    def test_non_utf8_file_falls_back_to_filename(
        self,
        minimal_manifest: tuple[Path, Path],
    ) -> None:
        manifest_path, root = minimal_manifest
        (root / "latin1.md").write_bytes(b"---\ntype: X\n---\n\xe9\n")
        manifest = load_manifest(manifest_path)

        indexes = generate_indexes(manifest)

        assert "[latin1](latin1.md)" in indexes[root / "index.md"]

    def test_respects_exclude_patterns(self, tmp_path: Path) -> None:
        import yaml

        root = tmp_path / "root"
        root.mkdir()
        (root / "keep.md").write_text(
            "---\ntype: Reference\ntitle: Keep\n---\n", encoding="utf-8"
        )
        excluded_dir = root / "excluded"
        excluded_dir.mkdir()
        (excluded_dir / "skip.md").write_text(
            "---\ntype: Reference\ntitle: Skip\n---\n", encoding="utf-8"
        )
        manifest_path = tmp_path / "manifest.yaml"
        manifest_path.write_text(
            yaml.dump(
                {
                    "okf_version": "0.1",
                    "base": {
                        "name": "test-base",
                        "roots": [
                            {
                                "path": root.as_posix(),
                                "exclude_patterns": ["excluded/**"],
```
