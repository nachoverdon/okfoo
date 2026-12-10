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
            "or --vault pointing to an okf-vault.json.",
            file=sys.stderr,
        )
        return 2

    try:
        report = run_audit(bundle_paths, vault_paths, manifest=manifest_obj)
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


def _index_one(manifest: Manifest, apply: bool, title: str | None = None) -> None:
    if title is not None:
        print(f"\n=== {title} ===")
    indexes = generate_indexes(manifest)
    diffs = _diff_indexes(indexes)
    if not diffs:
        print("index.md up to date")
        return
    if apply:
        for path in sorted(diffs):
            path.write_text(indexes[path], encoding="utf-8")
        print(f"Written {len(diffs)} index.md file(s):")
        for path in sorted(diffs):
            print(f"  {path}")
    else:
        for path in sorted(diffs):
            print(f"--- {path} ---")
            print(diffs[path] or "(new file)")
        print(f"({len(diffs)} index.md to write — re-run with --apply)")


def _cmd_index(args: argparse.Namespace) -> int:
    if args.vault and not args.manifest:
        vault_path = Path(args.vault)
        if vault_path.suffix.lower() == ".json":
            try:
                vault_cfg = load_vault(vault_path)
            except VaultError as exc:
                print(f"Vault error: {exc}", file=sys.stderr)
                return 2
            for bundle in vault_cfg.bundles:
                try:
                    manifest = load_manifest(bundle.manifest_path)
                except ManifestError as exc:
                    print(
                        f"Warning: skipping {bundle.path.name}: {exc}", file=sys.stderr
                    )
                    continue
                _index_one(manifest, args.apply, title=bundle.path.name)
            return 0
    if not args.manifest:
        print(
            "Error: Provide --manifest, or --vault pointing to an okf-vault.json.",
            file=sys.stderr,
        )
        return 2
    try:
        manifest = load_manifest(Path(args.manifest))
    except ManifestError as exc:
        print(f"Manifest error: {exc}", file=sys.stderr)
        return 2
    _index_one(manifest, args.apply)
    return 0


# ---------------------------------------------------------------------------
# Generation / import
# ---------------------------------------------------------------------------


def _cmd_init(args: argparse.Namespace) -> int:
    root = Path(args.dir).resolve()
    bundle = root / DEFAULT_OUTPUT
    bundle.mkdir(parents=True, exist_ok=True)
    manifest = root / DEFAULT_MANIFEST
    if manifest.exists() and not args.force:
        print(f"Manifest already exists: {manifest} (use --force to overwrite)")
    else:
        manifest.write_text(_INIT_MANIFEST, encoding="utf-8")
        print(f"Wrote {manifest}")
    index = bundle / "index.md"
    if not index.exists():
        index.write_text(
            '---\nokf_version: "0.3"\ntitle: Project knowledge base\n'
            "description: Knowledge generated from the repository by okfoo.\n---\n\n"
            "# Knowledge\n\n",
            encoding="utf-8",
        )
    print(f"Bundle: {bundle}")
    print("Next: okfoo sync")
    return 0


def _manifest_sync_excludes(repo: Path) -> tuple[str, ...]:
    """Return sync excludes declared by the repository's manifest roots."""
    path = repo / DEFAULT_MANIFEST
    if not path.exists():
        return ()
    try:
        manifest = load_manifest(path)
    except ManifestError as exc:
        print(f"Warning: ignoring manifest excludes: {exc}", file=sys.stderr)
        return ()
    patterns: list[str] = []
    for root in manifest.base.roots:
        for pattern in root.exclude_patterns:
            if pattern not in patterns:
                patterns.append(pattern)
    return tuple(patterns)


def _cmd_sync(args: argparse.Namespace) -> int:
    repo = Path(args.repo).resolve()
    output = Path(args.output)
    excludes = (
        *DEFAULT_EXCLUDES,
        *(args.exclude or ()),
        *_manifest_sync_excludes(repo),
    )
    report = generate(
        repo,
        output=output,
        state_path=Path(args.state) if args.state else DEFAULT_STATE,
        incremental=not args.full,
        dry_run=args.dry_run,
        excludes=excludes,
        includes=tuple(args.include or ()),
        use_gitignore=args.gitignore,
        max_files=args.max_files,
        max_bytes=args.max_bytes,
        jobs=args.jobs,
        api_concepts=args.api_concepts,
        api_min_lines=args.api_min_lines,
        api_max_per_file=args.api_max_per_file,
    )
    if not args.quiet:
        print(f"Repository: {git_root(repo)}")
        print(
            f"Written: {len(report.written)}  unchanged: {len(report.unchanged)}  "
            f"pruned: {len(report.pruned)}  skipped: {len(report.skipped)}"
        )
        if report.commit:
            print(f"Commit: {report.commit}")
        if args.dry_run:
            print("(dry-run — no files written)")
        if args.verbose:
            for path in report.skipped:
                try:
                    display = path.relative_to(repo)
                except ValueError:
                    display = path
                print(f"Skipped: {display}")
    return 0


def _cmd_watch(args: argparse.Namespace) -> int:
    repo = Path(args.repo).resolve()
    excludes = (
        *DEFAULT_EXCLUDES,
        *(args.exclude or ()),
        *_manifest_sync_excludes(repo),
    )
    watch(
        repo,
        output=Path(args.output),
        interval=args.interval,
        once=args.once,
        quiet=args.quiet,
        verbose=args.verbose,
        jobs=args.jobs,
        excludes=excludes,
        includes=tuple(args.include or ()),
        use_gitignore=args.gitignore,
        api_concepts=args.api_concepts,
        api_min_lines=args.api_min_lines,
        api_max_per_file=args.api_max_per_file,
    )
    return 0


def _cmd_add(args: argparse.Namespace) -> int:
    repo = Path(args.repo).resolve()
    output = Path(args.output)
    sources = [Path(p).resolve() for p in args.files]
    urls = list(args.url or [])
    if not sources and not urls:
        print("Import error: provide files or --url", file=sys.stderr)
        return 2

    failures = 0
    if sources:
        try:
            results = import_documents(
                sources, output=output, repo_root=repo, dry_run=args.dry_run
            )
        except ImportError_ as exc:
            print(f"Import error: {exc}", file=sys.stderr)
            failures += 1
            results = []
        for result in results:
            print(f"{result.source} → {len(result.concepts)} concept(s)")
            for warning in result.warnings:
                print(f"  warning: {warning}")

    for url in urls:
        try:
            result = import_url(
                url,
                output=output,
                repo_root=repo,
                allow_private=args.allow_private,
                dry_run=args.dry_run,
            )
        except ImportError_ as exc:
            print(f"Import error: {exc}", file=sys.stderr)
            failures += 1
            continue
        print(f"{url} → {len(result.concepts)} concept(s)")
        for warning in result.warnings:
            print(f"  warning: {warning}")

    if args.dry_run:
        print("(dry-run — no files written)")
    return 1 if failures else 0


def _cmd_prune(args: argparse.Namespace) -> int:
    removed = prune_orphans(
        Path(args.repo).resolve(), output=Path(args.output), dry_run=args.dry_run
    )
    for path in removed:
        print(("would remove " if args.dry_run else "removed ") + str(path))
    return 0


# ---------------------------------------------------------------------------
# Search / MCP
# ---------------------------------------------------------------------------


def _default_index_path(bundle: Path, explicit: str | None) -> Path:
    return Path(explicit) if explicit else bundle / ".okfoo" / "vector.json"


def _embedder_for_store(store: VectorStore, preferred: str) -> Embedder:
    """Resolve an embedder compatible with a persisted index.

    Raises:
        ValueError: If the requested backend does not match the index.
    """
    stored = store.embedder_name
    if preferred == "auto":
        if stored.startswith("hash"):
            return get_embedder("hash")
        if stored.startswith("onnx:"):
            return get_embedder("onnx")
        return get_embedder("minilm", model_name=stored)
    if preferred == "hash":
        if not stored.startswith("hash"):
            raise ValueError(
                f"index uses {stored!r}, not the hash embedder; "
                "rebuild with 'okfoo vector index --embedder hash'"
            )
        return get_embedder("hash")
    if preferred == "onnx":
        if not stored.startswith("onnx:"):
            raise ValueError(
                f"index uses {stored!r}, not ONNX; "
                "rebuild with 'okfoo vector index --embedder onnx'"
            )
        return get_embedder("onnx")
    if preferred == "minilm":
        if stored.startswith(("hash", "onnx:")):
            raise ValueError(
                f"index uses {stored!r}, not sentence-transformers; "
                "rebuild with 'okfoo vector index --embedder minilm'"
            )
        return get_embedder("minilm", model_name=stored)
    raise ValueError(f"unknown embedder {preferred!r}")


def _cmd_search(args: argparse.Namespace) -> int:
    bundle = Path(args.bundle).resolve()
    concepts = load_bundle(bundle)
    index_path = _default_index_path(bundle, getattr(args, "vector", None))
    preferred = getattr(args, "embedder", "auto")
    bm25_path = (
        None if getattr(args, "no_cache", False) else bundle / ".okfoo" / "bm25.json"
    )

    store: VectorStore | None = None
    embedder: Embedder | None = None
    if args.semantic and index_path.exists():
        try:
            store = VectorStore.load(index_path)
            embedder = _embedder_for_store(store, preferred)
        except (VectorIndexError, ValueError):
            store = None
            embedder = None

    try:
        if store is not None and embedder is not None:
            by_id = {c.concept_id: c for c in concepts if c.concept_id}
            lexical_index = (
                BM25Index.load_or_build(concepts, bm25_path)
                if bm25_path is not None
                else BM25Index.build(concepts)
            )
            lexical_hits = lexical_index.search(
                args.query, top_k=max(args.top_k * 4, 20)
            )
            semantic_hits = search_hits(
                store, embedder, args.query, by_id, top_k=max(args.top_k * 4, 20)
            )
            hits = fuse_hits(
                lexical_hits,
                semantic_hits,
                lexical_weight=args.lexical_weight,
                semantic_weight=1.0 - args.lexical_weight,
                top_k=args.top_k,
            )
        else:
            hits = search_concepts(
                concepts,
                args.query,
                top_k=args.top_k,
                semantic=args.semantic,
                lexical_weight=args.lexical_weight,
                semantic_weight=1.0 - args.lexical_weight,
                cache_path=bm25_path,
                semantic_embedder=(get_embedder(preferred) if args.semantic else None),
            )
    except (SemanticUnavailable, VectorIndexError, ImportError) as exc:
        print(f"Semantic search unavailable: {exc}", file=sys.stderr)
        return 1

    if args.group_by:
        groups = group_hits(hits, group_by=args.group_by)
        if args.json_output:
            payload = {
                key: [
                    {"path": h.path, "score": h.score, "channel": h.channel}
                    for h in members
                ]
                for key, members in groups.items()
            }
            print(json.dumps(payload, indent=2, ensure_ascii=False))
        else:
            for key, members in groups.items():
                print(f"\n{key} ({len(members)} hit(s))")
                for hit in members:
                    print(
                        f"  [{hit.channel}] {hit.title or hit.path} ({hit.score:.3f})"
                    )
        return 0

    if args.json_output:
        print(
            json.dumps(
                [
                    {
                        "path": hit.path,
                        "title": hit.title,
                        "score": hit.score,
                        "channel": hit.channel,
                        "snippet": hit.snippet,
                    }
                    for hit in hits
                ],
                indent=2,
                ensure_ascii=False,
            )
        )
        return 0
    if not hits:
        print("No results.")
        return 0
    for rank, hit in enumerate(hits, start=1):
        print(f"{rank:>2}. [{hit.channel}] {hit.title or hit.path} ({hit.score:.3f})")
        if hit.snippet:
            print(f"    {hit.snippet}")
    return 0


def _cmd_status(args: argparse.Namespace) -> int:
    bundle = Path(args.bundle).resolve()
    concepts = load_bundle(bundle)
    by_type: dict[str, int] = {}
    stale = 0
    for concept in concepts:
        by_type[concept.type] = by_type.get(concept.type, 0) + 1
        if concept.is_stale:
            stale += 1
    payload: dict[str, Any] = {
        "bundle": str(bundle),
        "concepts": len(concepts),
        "by_type": dict(sorted(by_type.items())),
        "stale": stale,
    }
    if args.json_output:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print(f"Bundle: {payload['bundle']}")
        print(f"Concepts: {payload['concepts']}")
        print(f"Stale: {payload['stale']}")
        for concept_type, count in payload["by_type"].items():
            print(f"  {concept_type}: {count}")
    return 0


def _cmd_graph(args: argparse.Namespace) -> int:
    bundle = Path(args.bundle).resolve()
    graph = build_graph(load_bundle(bundle), bundle)
    if args.format == "json":
        text = json.dumps(graph, indent=2, ensure_ascii=False)
    elif args.format == "dot":
        lines = ["digraph okf {", '  rankdir="LR";']
        for node in graph["nodes"]:
            lines.append(
                f'  "{node["id"]}" [label="{_dot_escape(str(node["title"]))}"];'
            )
        for edge in graph["edges"]:
            lines.append(f'  "{edge["source"]}" -> "{edge["target"]}";')
        lines.append("}")
        text = "\n".join(lines)
    else:
        ids = {node["id"]: f"n{index}" for index, node in enumerate(graph["nodes"])}
        lines = ["graph LR"]
        for node in graph["nodes"]:
            lines.append(f'  {ids[node["id"]]}["{_dot_escape(str(node["title"]))}"]')
        for edge in graph["edges"]:
            source = ids.get(edge["source"])
            target = ids.get(edge["target"])
            if source and target:
                lines.append(f"  {source} --> {target}")
        text = "\n".join(lines)

    if args.output:
        Path(args.output).write_text(text + "\n", encoding="utf-8")
        print(f"Wrote {args.output}")
    else:
        print(text)
    return 0


@beartype
def _dot_escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")


def _cmd_export(args: argparse.Namespace) -> int:
    concepts = load_bundle(Path(args.bundle).resolve())
    records = [
        {
            "path": concept.concept_id,
            "id": concept.okf_id,
            "type": concept.type,
            "title": concept.title,
            "description": concept.description,
            "tags": list(concept.tags),
            "status": concept.status,
            "trust": concept.trust_tier().value,
            "stale": concept.is_stale,
            "frontmatter": concept.frontmatter,
            "body": concept.body,
        }
        for concept in concepts
    ]
    if args.format == "jsonl":
        text = "\n".join(json.dumps(r, ensure_ascii=False) for r in records)
        if records:
            text += "\n"
    else:
        text = json.dumps(records, indent=2, ensure_ascii=False) + "\n"

    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
        print(f"Exported {len(records)} concept(s) to {args.output}")
    else:
        sys.stdout.write(text)
    return 0


def _cmd_bench(args: argparse.Namespace) -> int:
    results = benchmark(
        Path(args.repo).resolve(),
        bundle=Path(args.bundle),
        manifest=Path(args.manifest),
        runs=args.runs,
        jobs=args.jobs,
        query=args.query,
    )
    if args.json_output:
        print(
            json.dumps(
                [dataclasses.asdict(result) for result in results],
                indent=2,
                ensure_ascii=False,
            )
        )
    else:
        print(format_table(results))
    if args.budget:
        try:
            budgets = load_budget(Path(args.budget))
        except ValueError as exc:
            print(f"Budget error: {exc}", file=sys.stderr)
            return 2
        failures = budget_failures(results, budgets)
        if failures:
            for failure in failures:
                print(f"Budget exceeded: {failure}", file=sys.stderr)
            return 1
    return 0


def _cmd_doctor(args: argparse.Namespace) -> int:
    repo = Path(args.repo).resolve()
    bundle = Path(args.bundle)
    bundle_path = bundle if bundle.is_absolute() else repo / bundle
    index_path = _default_index_path(bundle_path, args.index)
    checks = run_doctor_checks(
        repo,
        manifest=Path(args.manifest),
        bundle=bundle,
        index_path=index_path,
    )
    if args.json_output:
        print(
            json.dumps(
                [
                    {"name": c.name, "status": c.status, "detail": c.detail}
                    for c in checks
                ],
                indent=2,
                ensure_ascii=False,
            )
        )
    else:
        for check in checks:
            print(f"[{check.status:<4}] {check.name:<12} {check.detail}")
    return doctor_exit_code(checks)


def _cmd_manifest(args: argparse.Namespace) -> int:
    bundle = Path(args.bundle).resolve()
    concepts = load_bundle(bundle)
    types = tuple(part for part in (args.type or "").split(",") if part)
    tags = tuple(part for part in (args.tag or "").split(",") if part)
    governance = tuple(part for part in (args.governance or "").split(",") if part)
    payload = tool_manifest(
        concepts,
        limit=args.limit,
        offset=args.offset,
        types=types,
        tags=tags,
        for_path=args.for_path,
        governance=governance,
        mode=args.mode,
        max_tokens=args.max_tokens,
    )
    if args.stale_refs:
        from okfoo.tool import stale_refs

        payload["stale_refs"] = stale_refs(concepts, Path(args.repo).resolve())
    if args.json_output:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 0
    for item in payload["items"]:
        identifier = item.get("id") or "-"
        print(
            f"{identifier:<36} {item['governance']:<10} "
            f"{item['type']:<18} {item['title']}"
        )
    print(
        f"({payload['total']} total, showing {len(payload['items'])}, "
        f"offset {payload['offset']})"
    )
    if "stale_refs" in payload:
        stale = payload["stale_refs"]
        for entry in stale["stale"]:
            print(f"stale ref: {entry['path']} -> {entry['ref']}")
        if not stale["complete"]:
            print("(stale-ref scan incomplete: file cap reached)")
    return 0


def _cmd_context(args: argparse.Namespace) -> int:
    refs = tuple(part for part in (args.refs or "").split(",") if part)
    items = tool_context(load_bundle(Path(args.bundle).resolve()), refs)
    if args.json_output:
        print(json.dumps(items, indent=2, ensure_ascii=False))
    else:
        for item in items:
            print(f"# {item['title']} ({item['path']})")
            print(item["body"].rstrip())
            print()
    return 0 if items else 1


def _cmd_mcp(args: argparse.Namespace) -> int:
    values = args.bundle or [str(DEFAULT_OUTPUT)]
    bundles: dict[str, Path] = {}
    for value in values:
        if "=" in value:
            name, raw_path = value.split("=", 1)
        else:
            raw_path = value
            name = Path(raw_path).name or "default"
        name = name.strip() or "default"
        if name in bundles:
            print(f"Error: duplicate bundle name {name!r}", file=sys.stderr)
            return 2
        bundles[name] = Path(raw_path).resolve()

    if not getattr(args, "http", False):
        serve(bundles)
        return 0
    token = getattr(args, "token", None) or os.environ.get("OKFOO_MCP_TOKEN")
    host = getattr(args, "host", "127.0.0.1")
    if not is_loopback_host(host) and not token and not args.allow_unauthenticated:
        print(
            "Error: binding a non-loopback host requires a token "
            "(--token or OKFOO_MCP_TOKEN) or --allow-unauthenticated.",
            file=sys.stderr,
        )
        return 2
    serve_http(
        bundles,
        host=host,
        port=args.port,
        token=token,
        allowed_origins=tuple(args.allow_origin or ()),
    )
    return 0


# ---------------------------------------------------------------------------
# Identity / memory / hook
# ---------------------------------------------------------------------------


def _cmd_identity(args: argparse.Namespace) -> int:
    bundle = Path(args.bundle).resolve()
    if args.action == "ensure":
        try:
            report = ensure_ids(bundle, apply=args.apply)
        except IdentityError as exc:
            print(f"Identity error: {exc}", file=sys.stderr)
            return 1
        if args.json_output:
            print(
                json.dumps(
                    {
                        "planned": {str(k): v for k, v in report.planned.items()},
                        "applied": [str(p) for p in report.applied],
                        "conflicts": report.conflicts,
                    },
                    indent=2,
                )
            )
        else:
            for planned_path, new_id in report.planned.items():
                print(f"{planned_path} -> {new_id}")
            print(f"{len(report.planned)} planned, {len(report.applied)} applied")
            if not args.apply:
                print("(dry-run — re-run with --apply)")
        return 0
    path = resolve_ref(bundle, args.ref)
    if path is None:
        print(f"Not found: {args.ref}", file=sys.stderr)
        return 1
    print(path)
    return 0


def _cmd_memory(args: argparse.Namespace) -> int:
    bundle = Path(args.bundle).resolve()
    if args.action == "queue":
        for item in review_queue(load_bundle(bundle)):
            print(f"{item.concept.path}  confidence={item.confidence}")
        return 0
    if args.action == "check":
        result = memory_check(load_bundle(bundle), args.query, threshold=args.threshold)
        if args.json_output:
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(result["verdict"])
            for candidate in result["candidates"]:
                print(
                    f"  {candidate['path']}  {candidate['score']:.3f}  "
                    f"{candidate['title'] or ''}"
                )
        return 0
    try:
        concept = review(
            Path(args.path).resolve(),
            action=args.review_action,
            expected_state=args.expected_state,
            bundle=bundle,
        )
    except MemoryError_ as exc:
        print(f"Memory error: {exc}", file=sys.stderr)
        return 1
    print(f"{concept.path}: memory_state={concept.frontmatter.get('memory_state')}")
    return 0


def _cmd_capture(args: argparse.Namespace) -> int:
    bundle = Path(args.bundle).resolve()
    tags = tuple(getattr(args, "tag", None) or ())
    try:
        if args.command == "note":
            result = capture_note(
                bundle,
                title=args.title,
                body=args.body,
                idempotency_key=args.key,
                tags=tags,
            )
        elif args.command == "feedback":
            result = capture_feedback(
                bundle,
                title=args.title,
                body=args.body,
                idempotency_key=args.key,
                tags=tags,
            )
        else:
            result = append_log(bundle, entry=args.entry, idempotency_key=args.key)
    except CaptureError as exc:
        print(f"Capture error: {exc}", file=sys.stderr)
        return 1
    state = "created" if result.created else "existing"
    print(f"{state}: {result.path}")
    return 0


def _cmd_hook(args: argparse.Namespace) -> int:
    repo = Path(args.repo).resolve()
    if args.uninstall:
        if uninstall_hook(repo, hook_type=args.type):
            print(f"Removed {args.type} hook")
            return 0
        print("No okfoo hook to remove")
        return 1
    hook = install_hook(repo, hook_type=args.type)
    print(f"Installed {args.type} hook: {hook}")
    return 0


# ---------------------------------------------------------------------------
# Vector / eval / agent / dashboard
# ---------------------------------------------------------------------------


def _cmd_vector(args: argparse.Namespace) -> int:
    bundle = Path(args.bundle).resolve()
    index_path = _default_index_path(bundle, args.index)

    if args.action == "status":
        try:
            info = vector_status(index_path)
        except VectorIndexError as exc:
            print(f"Vector index unavailable: {exc}", file=sys.stderr)
            return 1
        if args.json_output:
            print(json.dumps(info, indent=2, ensure_ascii=False))
        else:
            print(f"Index: {info['path']}")
            print(f"Format: v{info['format_version']}  Embedder: {info['embedder']}")
            print(f"Dimension: {info['dimension']}")
            print(f"Chunks: {info['chunks']}  Concepts: {info['concepts']}")
            print(f"Built: {info['built_at']}")
        return 0

    concepts = load_bundle(bundle)
    try:
        embedder = get_embedder(args.embedder)
    except ImportError as exc:
        print(f"Embedder unavailable: {exc}", file=sys.stderr)
        return 1
    previous: VectorStore | None = None
    if getattr(args, "incremental", False) and index_path.exists():
        try:
            previous = VectorStore.load(index_path)
        except VectorIndexError:
            previous = None
    store = build_and_save(concepts, embedder, index_path, previous=previous)
    print(
        f"Indexed {store.size} chunks from {len(concepts)} concepts "
        f"with {store.embedder_name} → {index_path}"
    )
    if previous is not None:
        prior = {item.key: item.content_hash for item in previous.items}
        reused = sum(
            1 for item in store.items if prior.get(item.key) == item.content_hash
        )
        print(f"Reused {reused}/{store.size} chunk vectors")
    return 0


def _cmd_eval(args: argparse.Namespace) -> int:
    bundle = Path(args.bundle).resolve()
    concepts = load_bundle(bundle)
    try:
        golden = GoldenSet.load(Path(args.golden))
    except (OSError, ValueError) as exc:
        print(f"Golden set error: {exc}", file=sys.stderr)
        return 1

    strategies = tuple(
        part.strip() for part in args.strategies.split(",") if part.strip()
    )
    if getattr(args, "compare", False):
        strategies = ("lexical", "semantic", "hybrid")
    if not strategies:
        print("No strategies selected.", file=sys.stderr)
        return 1
    if any(s not in {"lexical", "semantic", "hybrid"} for s in strategies):
        print("Strategies must be lexical, semantic or hybrid.", file=sys.stderr)
        return 1

    store: VectorStore | None = None
    embedder: Embedder | None = None
    index_path = _default_index_path(bundle, args.vector)
    if any(s in {"semantic", "hybrid"} for s in strategies):
        if index_path.exists():
            try:
                store = VectorStore.load(index_path)
                embedder = _embedder_for_store(store, args.embedder)
            except (VectorIndexError, ImportError, ValueError) as exc:
                print(f"Vector index unavailable: {exc}", file=sys.stderr)
                return 1
        else:
            print(
                f"Warning: no vector index at {index_path}; "
                "semantic/hybrid will build an in-memory index.",
                file=sys.stderr,
            )

    grouped_reports: list[GroupedEvalReport] = []
    ungrouped_reports: list[EvalReport] = []
    try:
        if args.group_by:
            grouped_reports = evaluate_grouped(
                concepts,
                golden,
                group_by=args.group_by,
                strategies=strategies,
                store=store,
                embedder=embedder,
            )
        else:
            ungrouped_reports = evaluate(
                concepts, golden, strategies=strategies, store=store, embedder=embedder
            )
    except (SemanticUnavailable, ImportError) as exc:
        print(f"Evaluation failed: {exc}", file=sys.stderr)
        return 1

    failures: list[str] = []
    if args.group_by:
        if args.json_output:
            print(
                json.dumps(
                    [report.to_dict() for report in grouped_reports],
                    indent=2,
                    ensure_ascii=False,
                )
            )
        else:
            for grouped in grouped_reports:
                grouped_agg = grouped.aggregate
                print(
                    f"{grouped.strategy:<9} group={grouped.group_by:<8} "
                    f"K={grouped.k}  SrcRecall={grouped_agg.relevant_source_recall:.4f}  "
                    f"NDCG={grouped_agg.group_ndcg:.4f}  Diversity={grouped_agg.diversity:.4f}  "
                    f"Occupancy={grouped_agg.same_source_occupancy:.4f}"
                )
                if (
                    args.min_src_recall is not None
                    and grouped_agg.relevant_source_recall < args.min_src_recall
                ):
                    failures.append(
                        f"{grouped.strategy}: source recall "
                        f"{grouped_agg.relevant_source_recall:.4f} < {args.min_src_recall}"
                    )
    else:
        if args.json_output:
            print(
                json.dumps(
                    [report.to_dict() for report in ungrouped_reports],
                    indent=2,
                    ensure_ascii=False,
                )
            )
        else:
            for ungrouped in ungrouped_reports:
                ungrouped_agg = ungrouped.aggregate
                positive = ungrouped.aggregate_positive
                print(
                    f"{ungrouped.strategy:<9} Recall@{ungrouped.k}={ungrouped_agg.recall:.4f}  "
                    f"Precision={ungrouped_agg.precision:.4f}  MRR={ungrouped_agg.mrr:.4f}  "
                    f"NDCG={ungrouped_agg.ndcg:.4f}  (n={ungrouped_agg.cases}, "
                    f"positive Recall={positive.recall:.4f})"
                )
        for ungrouped in ungrouped_reports:
            positive = ungrouped.aggregate_positive
            for metric, value, minimum in (
                ("recall", positive.recall, args.min_recall),
                ("mrr", positive.mrr, args.min_mrr),
                ("ndcg", positive.ndcg, args.min_ndcg),
            ):
                if minimum is not None and value < minimum:
                    failures.append(
                        f"{ungrouped.strategy}: {metric} {value:.4f} < {minimum}"
                    )

    if failures:
        print("Evaluation gate failed:", file=sys.stderr)
        for failure in failures:
            print(f"  - {failure}", file=sys.stderr)
        return 1
    return 0


def _cmd_agent(args: argparse.Namespace) -> int:
    repo = Path(args.repo).resolve()
    requested = args.client or ["all"]
    if "all" in requested:
        clients = agent_mod.ALL_CLIENTS
    else:
        clients = tuple(dict.fromkeys(requested))
    try:
        if args.action == "plan":
            actions = agent_mod.plan(repo, clients)
        elif args.action == "apply":
            actions = agent_mod.apply(repo, clients)
        elif args.action == "status":
            actions = agent_mod.status(repo, clients)
        else:
            actions = agent_mod.remove(repo, clients)
    except ValueError as exc:
        print(f"Agent error: {exc}", file=sys.stderr)
        return 2

    for action in actions:
        try:
            shown = action.path.relative_to(repo)
        except ValueError:
            shown = action.path
        suffix = f"  ({action.reason})" if action.reason else ""
        print(f"{action.action:<8} {action.client:<7} {shown}{suffix}")
    return 1 if any(a.action == "conflict" for a in actions) else 0


def _cmd_dashboard(args: argparse.Namespace) -> int:
    serve_dashboard(Path(args.bundle).resolve(), host=args.host, port=args.port)
    return 0


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------


@beartype
def build_parser() -> argparse.ArgumentParser:
    """Build the ``okfoo`` argparse parser."""
    parser = argparse.ArgumentParser(
        prog="okfoo",
        description="OKF v0.3 knowledge base: generate, validate, audit, search.",
    )
    parser.add_argument("--version", action="version", version=f"okfoo {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_init = subparsers.add_parser(
        "init", help="Initialize a v0.3 bundle and manifest."
    )
    p_init.add_argument("--dir", default=".")
    p_init.add_argument("--force", action="store_true")
    p_init.set_defaults(func=_cmd_init)

    p_sync = subparsers.add_parser(
        "sync", aliases=["scan"], help="Generate the bundle from Git."
    )
    p_sync.add_argument("--repo", default=".")
    p_sync.add_argument("--output", default=str(DEFAULT_OUTPUT))
    p_sync.add_argument("--full", action="store_true", help="Ignore incremental state.")
    p_sync.add_argument("--dry-run", action="store_true")
    p_sync.add_argument("--quiet", action="store_true")
    p_sync.add_argument(
        "--exclude",
        action="append",
        default=None,
        help="Additional exclude pattern (repeatable).",
    )
    p_sync.add_argument(
        "--include",
        action="append",
        default=None,
        help="Force-include a path or glob, even if ignored (repeatable).",
    )
    p_sync.add_argument(
        "--no-gitignore",
        dest="gitignore",
        action="store_false",
        default=True,
        help="Scan ignored untracked files too.",
    )
    p_sync.add_argument("--verbose", action="store_true", help="List skipped paths.")
    p_sync.add_argument("--max-files", type=int, default=5000)
    p_sync.add_argument("--max-bytes", type=int, default=1_000_000)
    p_sync.add_argument(
        "--jobs", type=int, default=0, help="Worker threads (0 = CPU count)."
    )
    p_sync.add_argument(
        "--api-concepts",
        action="store_true",
        help="Emit per-symbol API concepts for large source files.",
    )
    p_sync.add_argument(
        "--api-min-lines",
        type=int,
        default=DEFAULT_API_MIN_LINES,
        help="Minimum source lines for API concepts.",
    )
    p_sync.add_argument(
        "--api-max-per-file",
        type=int,
        default=DEFAULT_API_MAX_PER_FILE,
        help="Maximum API concepts per source file.",
    )
    p_sync.add_argument(
        "--state",
        default=None,
        help="Incremental state file (default: .okf/state.json).",
    )
    p_sync.set_defaults(func=_cmd_sync)

    p_watch = subparsers.add_parser(
        "watch", help="Poll the working tree and sync on change."
    )
    p_watch.add_argument("--repo", default=".")
    p_watch.add_argument("--output", default=str(DEFAULT_OUTPUT))
    p_watch.add_argument("--interval", type=float, default=1.0)
    p_watch.add_argument("--once", action="store_true")
    p_watch.add_argument("--quiet", action="store_true")
    p_watch.add_argument(
        "--exclude",
        action="append",
        default=None,
        help="Additional exclude pattern (repeatable).",
    )
    p_watch.add_argument(
        "--include",
        action="append",
        default=None,
        help="Force-include a path or glob, even if ignored (repeatable).",
    )
    p_watch.add_argument(
        "--no-gitignore",
        dest="gitignore",
        action="store_false",
        default=True,
        help="Scan ignored untracked files too.",
    )
    p_watch.add_argument("--verbose", action="store_true", help="List skipped paths.")
    p_watch.add_argument(
        "--jobs", type=int, default=0, help="Worker threads (0 = CPU count)."
    )
    p_watch.add_argument(
        "--api-concepts",
        action="store_true",
        help="Emit per-symbol API concepts for large source files.",
    )
    p_watch.add_argument(
        "--api-min-lines",
        type=int,
        default=DEFAULT_API_MIN_LINES,
        help="Minimum source lines for API concepts.",
    )
    p_watch.add_argument(
        "--api-max-per-file",
        type=int,
        default=DEFAULT_API_MAX_PER_FILE,
        help="Maximum API concepts per source file.",
    )
    p_watch.set_defaults(func=_cmd_watch)

    p_add = subparsers.add_parser(
        "add", help="Import documents (PDF/DOCX/XLSX/PPTX/HTML/CSV/TXT)."
    )
    p_add.add_argument("files", nargs="*")
    p_add.add_argument("--url", action="append", default=None, help="Import a URL.")
    p_add.add_argument("--allow-private", dest="allow_private", action="store_true")
    p_add.add_argument("--repo", default=".")
    p_add.add_argument("--output", default=str(DEFAULT_OUTPUT))
    p_add.add_argument("--dry-run", action="store_true")
    p_add.set_defaults(func=_cmd_add)

    p_prune = subparsers.add_parser(
        "prune", help="Remove generated concepts whose source vanished."
    )
    p_prune.add_argument("--repo", default=".")
    p_prune.add_argument("--output", default=str(DEFAULT_OUTPUT))
    p_prune.add_argument("--dry-run", action="store_true")
    p_prune.set_defaults(func=_cmd_prune)

    p_validate = subparsers.add_parser(
        "validate", aliases=["lint"], help="OKF compliance gate (exit 0/1)."
    )
    p_validate.add_argument("--manifest", default=None)
    p_validate.add_argument("--vault", default=None)
    p_validate.add_argument("--json", dest="json_output", action="store_true")
    p_validate.add_argument(
        "--strict",
        action="store_true",
        help="Treat warnings as a failure (exit 1).",
    )
    p_validate.add_argument(
        "--no-cache",
        dest="no_cache",
        action="store_true",
        help="Bypass the validation result cache.",
    )
    p_validate.add_argument("targets", nargs="*")
    p_validate.set_defaults(func=_cmd_validate)

    p_vm = subparsers.add_parser(
        "validate-manifest", help="Validate a manifest alone (exit 0/2)."
    )
    p_vm.add_argument("manifest")
    p_vm.add_argument("--json", dest="json_output", action="store_true")
    p_vm.set_defaults(func=_cmd_validate_manifest)

    p_audit = subparsers.add_parser(
        "audit", help="Inventory and descriptive diagnostic."
    )
    p_audit.add_argument("--manifest", default=None)
    p_audit.add_argument("--bundle", default=None)
    p_audit.add_argument("--vault", default=None)
    p_audit.add_argument("--apply", action="store_true")
    p_audit.set_defaults(func=_cmd_audit)

    p_index = subparsers.add_parser(
        "index", help="Generate index.md files (dry-run default)."
    )
    p_index.add_argument("--manifest", default=None)
    p_index.add_argument("--vault", default=None)
    p_index.add_argument("--apply", action="store_true")
    p_index.set_defaults(func=_cmd_index)

    p_search = subparsers.add_parser(
        "search", help="Search the bundle (lexical/semantic)."
    )
    p_search.add_argument("query")
    p_search.add_argument("--bundle", default=str(DEFAULT_OUTPUT))
    p_search.add_argument("-k", "--top-k", type=int, default=10)
    p_search.add_argument("--semantic", action="store_true")
    p_search.add_argument("--lexical-weight", type=float, default=0.5)
    p_search.add_argument(
        "--vector",
        default=None,
        help="Vector index path (default: <bundle>/.okfoo/vector.json).",
    )
    p_search.add_argument(
        "--embedder", default="auto", choices=["auto", "onnx", "minilm", "hash"]
    )
    p_search.add_argument(
        "--no-cache",
        dest="no_cache",
        action="store_true",
        help="Bypass the persistent BM25 index cache.",
    )
    p_search.add_argument(
        "--group-by", choices=["concept", "source", "folder"], default=None
    )
    p_search.add_argument("--json", dest="json_output", action="store_true")
    p_search.set_defaults(func=_cmd_search)

    p_status = subparsers.add_parser("status", help="Show bundle status.")
    p_status.add_argument("--bundle", default=str(DEFAULT_OUTPUT))
    p_status.add_argument("--json", dest="json_output", action="store_true")
    p_status.set_defaults(func=_cmd_status)

    p_graph = subparsers.add_parser(
        "graph", help="Export the bundle graph (json/dot/mermaid)."
    )
    p_graph.add_argument("--bundle", default=str(DEFAULT_OUTPUT))
    p_graph.add_argument("--format", choices=["json", "dot", "mermaid"], default="json")
    p_graph.add_argument("--output", default=None)
    p_graph.set_defaults(func=_cmd_graph)

    p_export = subparsers.add_parser("export", help="Export concepts as JSON or JSONL.")
    p_export.add_argument("--bundle", default=str(DEFAULT_OUTPUT))
    p_export.add_argument("--format", choices=["json", "jsonl"], default="jsonl")
    p_export.add_argument("--output", default=None)
    p_export.set_defaults(func=_cmd_export)

    p_bench = subparsers.add_parser(
        "bench", help="Benchmark scan, render, validate, vector and search."
    )
    p_bench.add_argument("--repo", default=".")
    p_bench.add_argument("--bundle", default=str(DEFAULT_OUTPUT))
    p_bench.add_argument("--manifest", default=str(DEFAULT_MANIFEST))
    p_bench.add_argument("--runs", type=int, default=3)
    p_bench.add_argument("--jobs", type=int, default=0)
    p_bench.add_argument("--query", default="knowledge")
    p_bench.add_argument(
        "--budget", default=None, help="Fail when a benchmark exceeds this JSON budget."
    )
    p_bench.add_argument("--json", dest="json_output", action="store_true")
    p_bench.set_defaults(func=_cmd_bench)

    p_doctor = subparsers.add_parser(
        "doctor", help="Run manifest/bundle/conformance/index health checks."
    )
    p_doctor.add_argument("--repo", default=".")
    p_doctor.add_argument("--manifest", default=str(DEFAULT_MANIFEST))
    p_doctor.add_argument("--bundle", default=str(DEFAULT_OUTPUT))
    p_doctor.add_argument("--index", default=None)
    p_doctor.add_argument("--json", dest="json_output", action="store_true")
    p_doctor.set_defaults(func=_cmd_doctor)

    p_manifest = subparsers.add_parser(
        "manifest", help="List concept metadata without reading bodies."
    )
    p_manifest.add_argument("--bundle", default=str(DEFAULT_OUTPUT))
    p_manifest.add_argument("--limit", type=int, default=100)
    p_manifest.add_argument("--offset", type=int, default=0)
    p_manifest.add_argument("--type", default=None, help="Comma-separated types.")
    p_manifest.add_argument("--tag", default=None, help="Comma-separated tags.")
    p_manifest.add_argument("--for-path", dest="for_path", default=None)
    p_manifest.add_argument("--governance", default=None)
    p_manifest.add_argument(
        "--mode", choices=["summary", "hit", "full"], default="full"
    )
    p_manifest.add_argument("--max-tokens", dest="max_tokens", type=int, default=None)
    p_manifest.add_argument("--stale-refs", dest="stale_refs", action="store_true")
    p_manifest.add_argument("--repo", default=".")
    p_manifest.add_argument("--json", dest="json_output", action="store_true")
    p_manifest.set_defaults(func=_cmd_manifest)

    p_context = subparsers.add_parser(
        "context", help="Read concepts by stable ID, concept ID or path."
    )
    p_context.add_argument("--refs", required=True, help="Comma-separated refs.")
    p_context.add_argument("--bundle", default=str(DEFAULT_OUTPUT))
    p_context.add_argument("--json", dest="json_output", action="store_true")
    p_context.set_defaults(func=_cmd_context)

    for capture_action, capture_help in (
        ("note", "Capture a durable note (proposed memory)."),
        ("feedback", "Capture feedback as a concept."),
    ):
        p_capture = subparsers.add_parser(capture_action, help=capture_help)
        p_capture.add_argument("--title", required=True)
        p_capture.add_argument("--body", required=True)
        p_capture.add_argument("--key", required=True, help="Idempotency key.")
        p_capture.add_argument("--tag", action="append", default=None)
        p_capture.add_argument("--bundle", default=str(DEFAULT_OUTPUT))
        p_capture.set_defaults(func=_cmd_capture)

    p_log = subparsers.add_parser("log", help="Append a dated entry to log.md.")
    p_log.add_argument("--entry", required=True)
    p_log.add_argument("--key", default=None, help="Optional idempotency key.")
    p_log.add_argument("--bundle", default=str(DEFAULT_OUTPUT))
    p_log.set_defaults(func=_cmd_capture)

    p_mcp = subparsers.add_parser("mcp", help="Serve the bundle over MCP.")
    p_mcp.add_argument(
        "--bundle",
        action="append",
        default=None,
        help="[NAME=]DIR, repeatable for multi-bundle serving.",
    )
    p_mcp.add_argument(
        "--http", action="store_true", help="Use streamable HTTP instead of stdio."
    )
    p_mcp.add_argument("--host", default="127.0.0.1")
    p_mcp.add_argument("--port", type=int, default=8766)
    p_mcp.add_argument(
        "--token", default=None, help="Bearer token (or OKFOO_MCP_TOKEN)."
    )
    p_mcp.add_argument(
        "--allow-origin",
        dest="allow_origin",
        action="append",
        default=None,
        help="Extra browser origin allowed by the HTTP transport.",
    )
    p_mcp.add_argument(
        "--allow-unauthenticated",
        dest="allow_unauthenticated",
        action="store_true",
        help="Permit non-loopback HTTP binds without a token (not recommended).",
    )
    p_mcp.set_defaults(func=_cmd_mcp)

    p_hook = subparsers.add_parser("hook", help="Install or remove a Git hook.")
    p_hook.add_argument("--repo", default=".")
    p_hook.add_argument(
        "--type", default="post-commit", choices=["post-commit", "pre-commit"]
    )
    p_hook.add_argument("--uninstall", action="store_true")
    p_hook.set_defaults(func=_cmd_hook)

    p_identity = subparsers.add_parser(
        "identity", help="Ensure or resolve stable okf_id values."
    )
    identity_sub = p_identity.add_subparsers(dest="action", required=True)
    p_ensure = identity_sub.add_parser("ensure")
    p_ensure.add_argument("--bundle", default=str(DEFAULT_OUTPUT))
    p_ensure.add_argument("--apply", action="store_true")
    p_ensure.add_argument("--json", dest="json_output", action="store_true")
    p_ensure.set_defaults(func=_cmd_identity)
    p_resolve = identity_sub.add_parser("resolve")
    p_resolve.add_argument("ref")
    p_resolve.add_argument("--bundle", default=str(DEFAULT_OUTPUT))
    p_resolve.add_argument("--json", dest="json_output", action="store_true")
    p_resolve.set_defaults(func=_cmd_identity)

    p_memory = subparsers.add_parser("memory", help="Temporal memory review workflow.")
    memory_sub = p_memory.add_subparsers(dest="action", required=True)
    p_queue = memory_sub.add_parser("queue")
    p_queue.add_argument("--bundle", default=str(DEFAULT_OUTPUT))
    p_queue.set_defaults(func=_cmd_memory)
    p_review = memory_sub.add_parser("review")
    p_review.add_argument("path")
    p_review.add_argument("--bundle", default=str(DEFAULT_OUTPUT))
    p_review.add_argument(
        "--review-action",
        dest="review_action",
        required=True,
        choices=["approve", "decline", "undo"],
    )
    p_review.add_argument("--expected-state", dest="expected_state", default=None)
    p_review.set_defaults(func=_cmd_memory)
    p_check = memory_sub.add_parser("check")
    p_check.add_argument("--query", required=True)
    p_check.add_argument("--bundle", default=str(DEFAULT_OUTPUT))
    p_check.add_argument("--threshold", type=float, default=0.25)
    p_check.add_argument("--json", dest="json_output", action="store_true")
    p_check.set_defaults(func=_cmd_memory)

    p_vector = subparsers.add_parser(
        "vector", help="Build or inspect a persistent vector index."
    )
    vector_sub = p_vector.add_subparsers(dest="action", required=True)
    for vector_action in ("index", "rebuild", "status"):
        p_v = vector_sub.add_parser(vector_action)
        p_v.add_argument("--bundle", default=str(DEFAULT_OUTPUT))
        p_v.add_argument(
            "--index",
            default=None,
            help="Index path (default: <bundle>/.okfoo/vector.json).",
        )
        p_v.add_argument(
            "--embedder", default="auto", choices=["auto", "onnx", "minilm", "hash"]
        )
        p_v.add_argument(
            "--incremental",
            action="store_true",
            help="Reuse vectors for unchanged chunks.",
        )
        p_v.add_argument("--json", dest="json_output", action="store_true")
        p_v.set_defaults(func=_cmd_vector)

    p_eval = subparsers.add_parser(
        "eval", help="Score retrieval against a golden query set."
    )
    p_eval.add_argument("--golden", required=True)
    p_eval.add_argument("--bundle", default=str(DEFAULT_OUTPUT))
    p_eval.add_argument(
        "--strategies",
        default="lexical",
        help="Comma-separated: lexical, semantic, hybrid.",
    )
    p_eval.add_argument(
        "--compare", action="store_true", help="Compare lexical, semantic and hybrid."
    )
    p_eval.add_argument("--vector", default=None)
    p_eval.add_argument(
        "--embedder", default="auto", choices=["auto", "onnx", "minilm", "hash"]
    )
    p_eval.add_argument(
        "--group-by",
        choices=["concept", "source", "folder"],
        default=None,
        help="Evaluate grouped projections instead of ungrouped results.",
    )
    p_eval.add_argument("--min-recall", type=float, default=None)
    p_eval.add_argument("--min-mrr", type=float, default=None)
    p_eval.add_argument("--min-ndcg", type=float, default=None)
    p_eval.add_argument(
        "--min-src-recall", dest="min_src_recall", type=float, default=None
    )
    p_eval.add_argument("--json", dest="json_output", action="store_true")
    p_eval.set_defaults(func=_cmd_eval)

    p_agent = subparsers.add_parser(
        "agent", help="Install project-local MCP config for agents."
    )
    agent_sub = p_agent.add_subparsers(dest="action", required=True)
    for agent_action in ("plan", "apply", "status", "remove"):
        p_a = agent_sub.add_parser(agent_action)
        p_a.add_argument("--repo", default=".")
        p_a.add_argument(
            "--client",
            action="append",
            choices=[
                "cursor",
                "claude",
                "codex",
                "antigravity",
                "opencode",
                "all",
            ],
            default=None,
            help="Client(s) to configure; may be repeated. Default: all.",
        )
        p_a.set_defaults(func=_cmd_agent)

    p_dashboard = subparsers.add_parser(
        "dashboard", help="Serve a read-only web dashboard."
    )
    p_dashboard.add_argument("--bundle", default=str(DEFAULT_OUTPUT))
    p_dashboard.add_argument("--host", default="127.0.0.1")
    p_dashboard.add_argument("--port", type=int, default=8765)
    p_dashboard.set_defaults(func=_cmd_dashboard)

    return parser


@beartype
def main(argv: list[str] | None = None) -> None:
    """Console-script entry point: ``okfoo <command>``."""
    parser = build_parser()
    args = parser.parse_args(argv)
    code: int = args.func(args)
    sys.exit(code)


if __name__ == "__main__":
    main()
