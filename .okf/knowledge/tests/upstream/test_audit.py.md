---
type: Source
title: test_audit.py
description: Source file tests/upstream/test_audit.py (python).
resource: /tests/upstream/test_audit.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /tests/upstream/test_audit.py
  title: tests/upstream/test_audit.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: 4028aab14e5c6e2d9ddc703c9eeccbb929796580fff3415aca46e674ff04a50c
okf_id: okf_3736c86a0971eab6e9e1bf810fcd311d
---

# Overview

Auto-generated concept for `tests/upstream/test_audit.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/upstream/test_audit.py` |
| Bytes | 23389 |
| Lines | 621 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `TestGetOkfStatus` | 27 |
| method | `TestGetOkfStatus.test_none_returns_non_conformant` | 28 |
| method | `TestGetOkfStatus.test_with_type_returns_conformant` | 31 |
| method | `TestGetOkfStatus.test_without_type_returns_partial` | 34 |
| class | `TestAnalyzeFile` | 43 |
| method | `TestAnalyzeFile.test_conformant_file` | 44 |
| method | `TestAnalyzeFile.test_reserved_index_detected` | 56 |
| method | `TestAnalyzeFile.test_non_conformant_without_frontmatter` | 65 |
| method | `TestAnalyzeFile.test_analyze_file_undecodable_marked_non_conformant` | 74 |
| method | `TestAnalyzeFile.test_subdirectory_depth` | 84 |
| function | `_make_report` | 100 |
| class | `TestComputeStats` | 122 |
| method | `TestComputeStats.test_empty_files` | 123 |
| method | `TestComputeStats.test_counts_concept_vs_reserved` | 129 |
| method | `TestComputeStats.test_counts_by_okf_status` | 139 |
| method | `TestComputeStats.test_counts_broken_wikilinks` | 150 |
| method | `TestComputeStats.test_counts_split_candidates` | 158 |
| class | `TestRunAudit` | 172 |
| method | `TestRunAudit.test_run_audit_smoke` | 173 |
| method | `TestRunAudit.test_manifest_less_reserved_files_at_multiple_depths_no_f001` | 194 |
| method | `TestRunAudit.test_manifest_driven_reserved_files_parity_with_manifest_less` | 209 |
| method | `TestRunAudit.test_non_utf8_file_reports_f001_and_audit_continues` | 238 |
| method | `TestRunAudit.test_manifest_less_non_reserved_file_still_triggers_f001` | 252 |
| method | `TestRunAudit.test_manifest_less_attested_computation_triggers_f005_only` | 265 |
| method | `TestRunAudit.test_manifest_less_non_root_index_with_frontmatter_triggers_r001` | 285 |
| method | `TestRunAudit.test_manifest_less_root_index_with_only_okf_version_passes` | 297 |
| class | `TestRunAuditMultiRoot` | 315 |
| method | `TestRunAuditMultiRoot.test_multi_root_report_structure` | 316 |
| method | `TestRunAuditMultiRoot.test_single_path_backward_compat` | 338 |
| method | `TestRunAuditMultiRoot.test_absolute_link_resolves_across_bundle_roots` | 352 |
| class | `TestRunAuditExclude` | 379 |
| method | `TestRunAuditExclude.test_excluded_files_absent_from_stats_and_files` | 380 |
| method | `TestRunAuditExclude.test_venv_excluded_from_stats` | 401 |
| method | `TestRunAuditExclude.test_target_filter_restricts_scan` | 418 |
| method | `TestRunAuditExclude.test_target_filter_no_overlap_raises_audit_error` | 433 |
| class | `TestRunAuditWithManifest` | 452 |
| method | `TestRunAuditWithManifest.test_manifest_diagnostics_present_without_gating` | 453 |
| method | `TestRunAuditWithManifest.test_diagnostics_match_validate` | 473 |
| method | `TestRunAuditWithManifest.test_without_manifest_diagnostics_are_core_only` | 505 |
| method | `TestRunAuditWithManifest.test_diagnostics_summary_consistent_with_per_file_sum` | 518 |
| method | `TestRunAuditWithManifest.test_split_candidate_derived_from_s202_diagnostic` | 541 |
| method | `TestRunAuditWithManifest.test_manifest_less_audit_reports_no_split_candidates` | 568 |
| class | `TestRunAuditDotPaths` | 591 |
| method | `TestRunAuditDotPaths._manifest` | 592 |
| method | `TestRunAuditDotPaths.test_dot_paths_skipped_only_on_03` | 615 |

## Content

Excerpt of `tests/upstream/test_audit.py` (captured at generation).

```python
"""Tests for the OKF audit module."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest

from okfoo.audit import (
    AuditError,
    FileReport,
    analyze_file,
    compute_stats,
    get_okf_status,
    run_audit,
)
from okfoo.manifest import RootConfig, load_manifest
from okfoo.scanner import MarkdownLink, WikiLink
from okfoo.validate import DEFAULT_RESERVED_FILES, run_validate

# ---------------------------------------------------------------------------
# get_okf_status
# ---------------------------------------------------------------------------


class TestGetOkfStatus:
    def test_none_returns_non_conformant(self) -> None:
        assert get_okf_status(None) == "non_conformant"

    def test_with_type_returns_conformant(self) -> None:
        assert get_okf_status({"type": "Reference"}) == "conformant"

    def test_without_type_returns_partial(self) -> None:
        assert get_okf_status({"title": "No type"}) == "partial"


# ---------------------------------------------------------------------------
# analyze_file
# ---------------------------------------------------------------------------


class TestAnalyzeFile:
    def test_conformant_file(
        self, tmp_path: Path, make_md: Callable[[Path, str], Path]
    ) -> None:
        bundle = tmp_path / "bundle"
        bundle.mkdir()
        f = make_md(bundle / "doc.md", "---\ntype: Reference\n---\n# Title\n")
        report = analyze_file(f, bundle, {}, DEFAULT_RESERVED_FILES)
        assert report.path == "doc.md"
        assert report.okf_status == "conformant"
        assert not report.is_reserved
        assert report.depth == 0

    def test_reserved_index_detected(
        self, tmp_path: Path, make_md: Callable[[Path, str], Path]
    ) -> None:
        bundle = tmp_path / "bundle"
        bundle.mkdir()
        f = make_md(bundle / "index.md", "# Index\n")
        report = analyze_file(f, bundle, {}, DEFAULT_RESERVED_FILES)
        assert report.is_reserved

    def test_non_conformant_without_frontmatter(
        self, tmp_path: Path, make_md: Callable[[Path, str], Path]
    ) -> None:
        bundle = tmp_path / "bundle"
        bundle.mkdir()
        f = make_md(bundle / "bare.md", "# Bare content\n")
        report = analyze_file(f, bundle, {}, DEFAULT_RESERVED_FILES)
        assert report.okf_status == "non_conformant"

    def test_analyze_file_undecodable_marked_non_conformant(
        self, tmp_path: Path
    ) -> None:
        bundle = tmp_path / "bundle"
        bundle.mkdir()
        f = bundle / "latin1.md"
        f.write_bytes(b"---\ntype: X\n---\n\xe9\n")
        report = analyze_file(f, bundle, {}, DEFAULT_RESERVED_FILES)
        assert report.okf_status == "non_conformant"

    def test_subdirectory_depth(
        self, tmp_path: Path, make_md: Callable[[Path, str], Path]
    ) -> None:
        bundle = tmp_path / "bundle"
        bundle.mkdir()
        f = make_md(bundle / "sub" / "doc.md", "---\ntype: Reference\n---\n")
        report = analyze_file(f, bundle, {}, DEFAULT_RESERVED_FILES)
        assert report.depth == 1
        assert report.path == "sub/doc.md"


# ---------------------------------------------------------------------------
# compute_stats
# ---------------------------------------------------------------------------


def _make_report(
    path: str = "doc.md",
    is_reserved: bool = False,
    okf_status: str = "conformant",
    wikilinks: list[WikiLink] | None = None,
    markdown_links: list[MarkdownLink] | None = None,
    split_candidate: bool = False,
) -> FileReport:
    return FileReport(
        path=path,
        depth=0,
        lines=10,
        chars=100,
        is_reserved=is_reserved,
        okf_status=okf_status,  # type: ignore[arg-type]
        frontmatter={"type": "Reference"},
        wikilinks=wikilinks or [],
        markdown_links=markdown_links or [],
        split_candidate=split_candidate,
    )
```
