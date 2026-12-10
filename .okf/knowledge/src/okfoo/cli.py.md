---
type: Source
title: cli.py
description: Source file src/okfoo/cli.py (python).
resource: /src/okfoo/cli.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T14:49:06+00:00'
sources:
- id: source
  resource: /src/okfoo/cli.py
  title: src/okfoo/cli.py
  last_modified: '2026-12-10T14:49:06+00:00'
x-okfoo-source-hash: 6b9c8dd0119fa7a6978fb831c2921884ba2ccfe07a41876744fd01c8332f9fb5
okf_id: okf_28c0e08bc48f53279963125aa1b74b0b
---

# Overview

Auto-generated concept for `src/okfoo/cli.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/cli.py` |
| Bytes | 71190 |
| Lines | 1957 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_print_audit_stats` | 170 |
| function | `_aggregate_audit_stats` | 198 |
| function | `_write_audit_report` | 221 |
| function | `_diff_indexes` | 233 |
| function | `_vault_index` | 255 |
| function | `_validate_full_vault` | 269 |
| function | `_cmd_validate` | 326 |
| function | `_cmd_validate_manifest` | 399 |
| function | `_cmd_audit` | 415 |
| function | `_index_one` | 521 |
| function | `_cmd_index` | 542 |
| function | `_cmd_init` | 581 |
| function | `_manifest_sync_excludes` | 604 |
| function | `_cmd_sync` | 622 |
| function | `_cmd_watch` | 666 |
| function | `_cmd_add` | 691 |
| function | `_cmd_prune` | 737 |
| function | `_default_index_path` | 751 |
| function | `_embedder_for_store` | 755 |
| function | `_cmd_search` | 792 |
| function | `_cmd_status` | 895 |
| function | `_cmd_graph` | 921 |
| function | `_dot_escape` | 957 |
| function | `_cmd_export` | 961 |
| function | `_cmd_bench` | 994 |
| function | `_cmd_doctor` | 1027 |
| function | `_cmd_manifest` | 1055 |
| function | `_cmd_context` | 1098 |
| function | `_cmd_mcp` | 1111 |
| function | `_cmd_identity` | 1153 |
| function | `_cmd_memory` | 1187 |
| function | `_cmd_capture` | 1219 |
| function | `_cmd_hook` | 1249 |
| function | `_cmd_vector` | 1267 |
| function | `_cmd_eval` | 1313 |
| function | `_cmd_agent` | 1438 |
| function | `_cmd_dashboard` | 1468 |
| function | `build_parser` | 1479 |
| function | `main` | 1948 |

## API Documentation

````text
[module] cli

Unified ``okfoo`` command-line interface.

Merges the okflint validator/audit/index commands with okf's generate, import,
search, MCP, identity, memory and Git-hook commands into one entry point.

[function] _manifest_sync_excludes

Return sync excludes declared by the repository's manifest roots.

[function] _embedder_for_store

Resolve an embedder compatible with a persisted index.

Raises:
    ValueError: If the requested backend does not match the index.

[function] build_parser

Build the ``okfoo`` argparse parser.

[function] main

Console-script entry point: ``okfoo <command>``.
````

## Content

Excerpt of `src/okfoo/cli.py` (captured at generation).

```python
"""Unified ``okfoo`` command-line interface.

Merges the okflint validator/audit/index commands with okf's generate, import,
search, MCP, identity, memory and Git-hook commands into one entry point.
"""

from __future__ import annotations

import argparse
import dataclasses
import difflib
import json
import os
import sys
from datetime import date
from pathlib import Path
from typing import Any

from beartype import beartype

from okfoo import __version__
from okfoo import agent as agent_mod
from okfoo.audit import AuditError, run_audit
from okfoo.bench import benchmark, budget_failures, format_table, load_budget
from okfoo.cache import run_validate_cached
from okfoo.capture import CaptureError, append_log, capture_feedback, capture_note
from okfoo.dashboard import build_graph
from okfoo.dashboard import serve as serve_dashboard
from okfoo.doctor import exit_code as doctor_exit_code
from okfoo.doctor import run_checks as run_doctor_checks
from okfoo.embeddings import Embedder, get_embedder
from okfoo.eval import (
    EvalReport,
    GoldenSet,
    GroupedEvalReport,
    evaluate,
    evaluate_grouped,
)
from okfoo.generate import (
    DEFAULT_API_MAX_PER_FILE,
    DEFAULT_API_MIN_LINES,
    DEFAULT_EXCLUDES,
    DEFAULT_OUTPUT,
    DEFAULT_STATE,
    generate,
    git_root,
    install_hook,
    prune_orphans,
    uninstall_hook,
)
from okfoo.identity import IdentityError, ensure_ids, resolve_ref
from okfoo.importer import ImportError_, import_documents, import_url
from okfoo.index import generate_indexes
from okfoo.manifest import Manifest, ManifestError, RootConfig, load_manifest
from okfoo.mcp import serve
from okfoo.mcp_http import is_loopback_host, serve_http
from okfoo.memory import MemoryError_, review, review_queue
from okfoo.parser import load_bundle
from okfoo.scanner import build_file_index
from okfoo.search import BM25Index, SemanticUnavailable, fuse_hits, group_hits
from okfoo.search import search as search_concepts
from okfoo.tool import context as tool_context
from okfoo.tool import manifest as tool_manifest
from okfoo.tool import memory_check
from okfoo.validate import Diagnostic, run_validate
from okfoo.vault import VaultError, load_vault
from okfoo.vector import (
    VectorIndexError,
    VectorStore,
    build_and_save,
    search_hits,
)
from okfoo.vector import status as vector_status
from okfoo.watch import watch

DEFAULT_MANIFEST = Path("okf-base.yaml")

_INIT_MANIFEST = """\
# okf-base.yaml — okfoo manifest (OKF v0.3)
okf_version: "0.3"

base:
  name: "Project knowledge base"
  roots:
    - path: ".okf/knowledge"
      exclude_patterns: [".git/**", ".ignored/**"]
  reserved_files:
    index: "index.md"
    log: "log.md"
  link_resolution:
    scope: base
    external_refs: []

profile:
  date_fields: [created, updated]
  types:
    Source:
      required: [type]
      optional: [title, description, resource, tags, sources, generated, verified,
                 status, superseded_by, stale_after, okf_id,
                 x-okfoo-source-hash]
      status_values: [draft, stable, deprecated]
    API:
      required: [type]
      optional: [title, description, resource, tags, sources, generated, verified,
                 status, superseded_by, stale_after, okf_id,
                 x-okfoo-source-hash, x-okfoo-api-source, x-okfoo-api-symbol]
      status_values: [draft, stable, deprecated]
    Document:
      required: [type]
      optional: [title, description, resource, tags, sources, generated, verified,
                 status, superseded_by, stale_after, okf_id,
                 x-okfoo-source-hash]
      status_values: [draft, stable, deprecated]
    "Document Chunk":
      required: [type]
      optional: [title, description, resource, tags, generated, derived,
                 derived_from, status, okf_id, x-okfoo-source-hash]
      status_values: [draft, stable, deprecated]
    File:
      required: [type]
      optional: [title, description, resource, tags, generated, sources, status,
                 okf_id, verified, superseded_by, stale_after, x-okfoo-source-hash]
      status_values: [draft, stable, deprecated]
    Configuration:
      required: [type]
      optional: [title, description, resource, tags, generated, sources, status,
                 okf_id, verified, superseded_by, stale_after, x-okfoo-source-hash]
      status_values: [draft, stable, deprecated]
    Script:
      required: [type]
      optional: [title, description, resource, tags, generated, sources, status,
                 okf_id, verified, superseded_by, stale_after, x-okfoo-source-hash]
      status_values: [draft, stable, deprecated]
    Query:
      required: [type]
      optional: [title, description, resource, tags, generated, sources, status,
                 okf_id, verified, superseded_by, stale_after, x-okfoo-source-hash]
      status_values: [draft, stable, deprecated]
    Note:
      required: [type]
      optional: [title, description, tags, generated, verified, status, okf_id,
                 memory_state, memory_confidence, memory_relation, memory_review,
                 x-okfoo-idempotency-key]
      status_values: [draft, stable, deprecated]
    Feedback:
      required: [type]
      optional: [title, description, tags, generated, verified, status, okf_id,
                 memory_state, memory_confidence, memory_relation, memory_review,
                 x-okfoo-idempotency-key]
      status_values: [draft, stable, deprecated]

hygiene:
  broken_links: warn
  split_candidates: warn
  reserved_files: off
  unknown_fields: warn
  okf_v02_shapes: warn
  legacy_forms: off
  stale_content: warn
  untyped_markdown: warn
"""


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------


def _print_audit_stats(
    stats: dict[str, Any],
    title: str | None = None,
    diagnostics_summary: dict[str, Any] | None = None,
) -> None:
    if title is not None:
        print(f"\n=== {title} ===")
    print(f"Files: {stats['total_files']} ({stats['total_concept_files']} concepts)")
    print(f"OKF status: {stats['by_okf_status']}")
    print(
        f"Wikilinks: {stats['total_wikilinks']} of which "
        f"{stats['broken_wikilinks']} broken"
    )
    print(
        f"MD links: {stats['total_markdown_links']} of which "
        f"{stats['broken_markdown_links']} broken"
    )
    print(f"Split candidates: {stats['split_candidates']}")
    if diagnostics_summary:
        by_severity = diagnostics_summary["by_severity"]
        by_tier = diagnostics_summary["by_tier"]
        tiers = "/".join(f"{k}={v}" for k, v in by_tier.items())
        print(
            f"Diagnostics: {by_severity['error']} errors, "
            f"{by_severity['warning']} warnings ({tiers})"
        )


def _aggregate_audit_stats(reports: list[dict[str, Any]]) -> dict[str, Any]:
    by_status: dict[str, int] = {"conformant": 0, "partial": 0, "non_conformant": 0}
    for report in reports:
        for key, value in report["stats"]["by_okf_status"].items():
            by_status[str(key)] = by_status.get(str(key), 0) + int(value)
    return {
        "total_files": sum(int(r["stats"]["total_files"]) for r in reports),
        "total_concept_files": sum(
            int(r["stats"]["total_concept_files"]) for r in reports
        ),
        "by_okf_status": by_status,
        "total_wikilinks": sum(int(r["stats"]["total_wikilinks"]) for r in reports),
        "broken_wikilinks": sum(int(r["stats"]["broken_wikilinks"]) for r in reports),
        "total_markdown_links": sum(
            int(r["stats"]["total_markdown_links"]) for r in reports
        ),
        "broken_markdown_links": sum(
            int(r["stats"]["broken_markdown_links"]) for r in reports
        ),
        "split_candidates": sum(int(r["stats"]["split_candidates"]) for r in reports),
    }


def _write_audit_report(report: dict[str, Any], suffix: str = "audit") -> None:
    outputs_dir = Path(".okfoo")
    outputs_dir.mkdir(exist_ok=True)
    today = date.today().strftime("%Y-%m-%d")
    version = 1
    while (outputs_dir / f"{today}_{suffix}_v{version}.json").exists():
        version += 1
    out = outputs_dir / f"{today}_{suffix}_v{version}.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Report: {out}")


def _diff_indexes(indexes: dict[Path, str]) -> dict[Path, str]:
    diffs: dict[Path, str] = {}
    for path, expected in indexes.items():
        current = path.read_text(encoding="utf-8") if path.exists() else ""
        if current == expected:
            continue
        diffs[path] = "".join(
            difflib.unified_diff(
                current.splitlines(keepends=True),
                expected.splitlines(keepends=True),
                fromfile=str(path) if path.exists() else "/dev/null",
                tofile=str(path),
            )
        )
    return diffs


# ---------------------------------------------------------------------------
# Validation commands (from okflint)
# ---------------------------------------------------------------------------


def _vault_index(vault_cfg: Any) -> dict[str, list[str]]:
    paths = [b.path for b in vault_cfg.bundles]
    excludes: dict[Path, list[str]] = {}
    for bundle in vault_cfg.bundles:
        try:
            manifest = load_manifest(bundle.manifest_path)
        except ManifestError:
            continue
        for root in manifest.base.roots:
            if root.exclude_patterns:
                excludes[root.path] = root.exclude_patterns
    return build_file_index(paths, excludes or None)


def _validate_full_vault(
    vault_cfg: Any, vault_index: dict[str, list[str]], args: argparse.Namespace
) -> int:
    all_errors: list[Diagnostic] = []
    max_code = 0
    warning_count = 0
    for bundle in vault_cfg.bundles:
        try:
            manifest = load_manifest(bundle.manifest_path)
        except ManifestError as exc:
            print(
                f"Warning: skipping bundle '{bundle.path.name}': {exc}",
                file=sys.stderr,
            )
            max_code = max(max_code, 2)
            continue
        try:
            errors, code = run_validate(
                bundle.manifest_path,
                [r.path for r in manifest.base.roots],
                vault_index=vault_index,
            )
        except ManifestError as exc:
            print(
                f"Warning: manifest error in '{bundle.path.name}': {exc}",
                file=sys.stderr,
            )
            max_code = max(max_code, 2)
            continue
        max_code = max(max_code, code)
        warning_count += sum(1 for error in errors if error.severity == "warning")
        if args.json_output:
            all_errors.extend(errors)
        else:
            for error in errors:
                label = "error" if error.severity == "error" else "warning"
                print(
                    f"{label}: [{error.code}] [{bundle.path.name}] "
                    f"{error.file} — {error.message}"
                )
    if args.json_output:
        print(
            json.dumps(
                [dataclasses.asdict(e) for e in all_errors],
                indent=2,
                ensure_ascii=False,
            )
        )
    elif max_code == 0:
        print("OK: All files are OKF-conformant.")
    if getattr(args, "strict", False) and max_code == 0 and warning_count:
        if not args.json_output:
            print(f"Strict mode: {warning_count} warning(s) treated as failure.")
        return 1
    return max_code


def _cmd_validate(args: argparse.Namespace) -> int:
    manifest_path = Path(args.manifest or DEFAULT_MANIFEST)
    vault_path = Path(args.vault) if args.vault else None
    vault_is_json = vault_path is not None and vault_path.suffix.lower() == ".json"

    vault_index = None
    if vault_is_json:
        try:
            vault_cfg = load_vault(vault_path)  # type: ignore[arg-type]
        except VaultError as exc:
            print(f"Vault error: {exc}", file=sys.stderr)
            return 2
        vault_index = _vault_index(vault_cfg)
        if not args.manifest:
            if args.targets:
                print(
                    "Error: --vault without --manifest combined with explicit "
                    "targets is ambiguous.",
                    file=sys.stderr,
                )
                return 2
            return _validate_full_vault(vault_cfg, vault_index, args)

    if args.targets:
        targets = [Path(t) for t in args.targets]
    else:
        try:
            manifest_obj = load_manifest(manifest_path)
        except ManifestError as exc:
            print(f"Manifest error: {exc}", file=sys.stderr)
            return 2
        targets = [r.path for r in manifest_obj.base.roots]

    try:
        errors, code = run_validate_cached(
            manifest_path,
            targets,
            vault_index=vault_index,
            use_cache=not getattr(args, "no_cache", False),
        )
    except ManifestError as exc:
        print(f"Manifest error: {exc}", file=sys.stderr)
        return 2

    strict_failure = (
        getattr(args, "strict", False)
        and code == 0
        and any(error.severity == "warning" for error in errors)
    )
    if strict_failure:
        code = 1

    if args.json_output:
        print(
            json.dumps(
                [dataclasses.asdict(e) for e in errors], indent=2, ensure_ascii=False
            )
        )
    else:
        for error in errors:
            icon = "❌" if error.severity == "error" else "⚠️"
            print(f"{icon} [{error.code}] {error.file} — {error.message}")
        if not errors:
            print("OK: All files are OKF-conformant.")
        else:
            errs = sum(1 for e in errors if e.severity == "error")
            warns = sum(1 for e in errors if e.severity == "warning")
            print(f"\n{errs} error(s), {warns} warning(s).")
            if strict_failure:
                print("Strict mode: warnings treated as failure.")
    return code


def _cmd_validate_manifest(args: argparse.Namespace) -> int:
    try:
        load_manifest(Path(args.manifest))
    except ManifestError as exc:
        if args.json_output:
            print(json.dumps({"valid": False, "errors": [str(exc)]}, indent=2))
        else:
            print(exc)
        return 2
    if args.json_output:
        print(json.dumps({"valid": True, "errors": []}, indent=2))
    else:
        print("valid")
    return 0


def _cmd_audit(args: argparse.Namespace) -> int:
    vault_path = Path(args.vault) if args.vault else None
    vault_is_json = vault_path is not None and vault_path.suffix.lower() == ".json"

    if vault_is_json:
        try:
            vault_cfg = load_vault(vault_path)  # type: ignore[arg-type]
        except VaultError as exc:
            print(f"Vault error: {exc}", file=sys.stderr)
            return 2
        vault_index = _vault_index(vault_cfg)

        if not args.bundle and not args.manifest:
            reports: list[dict[str, Any]] = []
            for bundle in vault_cfg.bundles:
                try:
                    manifest = load_manifest(bundle.manifest_path)
                except ManifestError as exc:
                    print(
                        f"Warning: skipping {bundle.path.name}: {exc}", file=sys.stderr
                    )
                    continue
                report = run_audit(
                    manifest.base.roots, [], vault_index=vault_index, manifest=manifest
                )
                reports.append(report)
                _print_audit_stats(
                    report["stats"],
                    title=bundle.path.name,
                    diagnostics_summary=report.get("diagnostics_summary"),
                )
            if reports:
                _print_audit_stats(_aggregate_audit_stats(reports), title="Total vault")
            if args.apply and reports:
                _write_audit_report({"reports": reports}, suffix="vault_audit")
            elif not args.apply:
                print("(dry-run — re-run with --apply to write the JSON report)")
            return 0

        manifest_obj: Manifest | None = None
        if args.manifest:
            try:
                manifest_obj = load_manifest(Path(args.manifest))
            except ManifestError as exc:
                print(f"Manifest error: {exc}", file=sys.stderr)
                return 2
            bundle_paths: list[RootConfig | Path] = list(manifest_obj.base.roots)
            target_filter = Path(args.bundle).resolve() if args.bundle else None
        else:
            bundle_paths = [RootConfig(path=Path(args.bundle), exclude_patterns=[])]
            target_filter = None
        try:
            report = run_audit(
                bundle_paths,
                [],
                target_filter=target_filter,
                vault_index=vault_index,
                manifest=manifest_obj,
            )
        except AuditError as exc:
            print(f"Audit error: {exc}", file=sys.stderr)
            return 2
        _print_audit_stats(
            report["stats"], diagnostics_summary=report.get("diagnostics_summary")
        )
        if args.apply:
            _write_audit_report(report)
        else:
            print("(dry-run — re-run with --apply to write the JSON report)")
        return 0

    manifest_obj = None
    if args.manifest:
        try:
            manifest_obj = load_manifest(Path(args.manifest))
        except ManifestError as exc:
            print(f"Manifest error: {exc}", file=sys.stderr)
            return 2
        bundle_paths = list(manifest_obj.base.roots)
        vault_paths = [r.path for r in manifest_obj.base.roots]
    elif args.bundle and args.vault:
        bundle_paths = [RootConfig(path=Path(args.bundle), exclude_patterns=[])]
        vault_paths = [Path(args.vault)]
    else:
        print(
            "Error: Provide either --manifest, both --bundle and --vault, "
```
