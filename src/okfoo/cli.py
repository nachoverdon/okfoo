"""Unified ``okfoo`` command-line interface.

Merges the okflint validator/audit/index commands with okf's generate, import,
search, MCP, identity, memory and Git-hook commands into one entry point.
"""

from __future__ import annotations

import argparse
import dataclasses
import difflib
import json
import sys
from datetime import date
from pathlib import Path
from typing import Any

from beartype import beartype

from okfoo import __version__
from okfoo.audit import AuditError, run_audit
from okfoo.generate import (
    DEFAULT_OUTPUT,
    generate,
    git_root,
    install_hook,
    prune_orphans,
    uninstall_hook,
)
from okfoo.identity import IdentityError, ensure_ids, resolve_ref
from okfoo.importer import ImportError_, import_documents
from okfoo.index import generate_indexes
from okfoo.manifest import Manifest, ManifestError, RootConfig, load_manifest
from okfoo.mcp import serve
from okfoo.memory import MemoryError_, review, review_queue
from okfoo.parser import load_bundle  # type: ignore[attr-defined]
from okfoo.scanner import build_file_index
from okfoo.search import SemanticUnavailable, group_hits
from okfoo.search import search as search_concepts
from okfoo.validate import run_validate
from okfoo.vault import VaultError, load_vault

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
                 status, superseded_by, stale_after, okf_id]
      status_values: [draft, stable, deprecated]
    Document:
      required: [type]
      optional: [title, description, resource, tags, sources, generated, verified,
                 status, superseded_by, stale_after, okf_id]
      status_values: [draft, stable, deprecated]
    "Document Chunk":
      required: [type]
      optional: [title, description, resource, tags, generated, derived, status]
      status_values: [draft, stable, deprecated]
    File:
      required: [type]
      optional: [title, description, resource, tags, generated, sources, status]
      status_values: [draft, stable, deprecated]
    Configuration:
      required: [type]
      optional: [title, description, resource, tags, generated, sources, status]
      status_values: [draft, stable, deprecated]
    Script:
      required: [type]
      optional: [title, description, resource, tags, generated, sources, status]
      status_values: [draft, stable, deprecated]
    Query:
      required: [type]
      optional: [title, description, resource, tags, generated, sources, status]
      status_values: [draft, stable, deprecated]
    Note:
      required: [type]
      optional: [title, description, tags, generated, verified, status, okf_id,
                 memory_state, memory_confidence, memory_relation, memory_review]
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
        errors, code = run_validate(manifest_path, targets, vault_index=vault_index)
    except ManifestError as exc:
        print(f"Manifest error: {exc}", file=sys.stderr)
        return 2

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
            print("✅ All files are OKF-conformant.")
        else:
            errs = sum(1 for e in errors if e.severity == "error")
            warns = sum(1 for e in errors if e.severity == "warning")
            print(f"\n{errs} error(s), {warns} warning(s).")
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
    manifest_obj: Manifest | None = None
    if args.manifest:
        try:
            manifest_obj = load_manifest(Path(args.manifest))
        except ManifestError as exc:
            print(f"Manifest error: {exc}", file=sys.stderr)
            return 2
        bundle_paths: list[RootConfig | Path] = list(manifest_obj.base.roots)
        vault_paths: list[Path] = [r.path for r in manifest_obj.base.roots]
    elif args.bundle and args.vault:
        bundle_paths = [RootConfig(path=Path(args.bundle), exclude_patterns=[])]
        vault_paths = [Path(args.vault)]
    else:
        print(
            "Error: Provide either --manifest or both --bundle and --vault.",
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


def _cmd_sync(args: argparse.Namespace) -> int:
    repo = Path(args.repo).resolve()
    output = Path(args.output)
    report = generate(
        repo,
        output=output,
        incremental=not args.full,
        dry_run=args.dry_run,
        max_files=args.max_files,
        max_bytes=args.max_bytes,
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
    return 0


def _cmd_add(args: argparse.Namespace) -> int:
    repo = Path(args.repo).resolve()
    output = Path(args.output)
    sources = [Path(p).resolve() for p in args.files]
    try:
        results = import_documents(
            sources, output=output, repo_root=repo, dry_run=args.dry_run
        )
    except ImportError_ as exc:
        print(f"Import error: {exc}", file=sys.stderr)
        return 1
    for result in results:
        print(f"{result.source} → {len(result.concepts)} concept(s)")
        for warning in result.warnings:
            print(f"  warning: {warning}")
    if args.dry_run:
        print("(dry-run — no files written)")
    return 0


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


def _cmd_search(args: argparse.Namespace) -> int:
    bundle = Path(args.bundle).resolve()
    concepts = load_bundle(bundle)
    try:
        hits = search_concepts(
            concepts,
            args.query,
            top_k=args.top_k,
            semantic=args.semantic,
            lexical_weight=args.lexical_weight,
            semantic_weight=1.0 - args.lexical_weight,
        )
    except SemanticUnavailable as exc:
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


def _cmd_mcp(args: argparse.Namespace) -> int:
    serve(Path(args.bundle).resolve())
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
    p_sync.add_argument("--max-files", type=int, default=5000)
    p_sync.add_argument("--max-bytes", type=int, default=1_000_000)
    p_sync.set_defaults(func=_cmd_sync)

    p_add = subparsers.add_parser(
        "add", help="Import documents (PDF/DOCX/XLSX/PPTX/HTML/CSV/TXT)."
    )
    p_add.add_argument("files", nargs="+")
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
        "--group-by", choices=["concept", "source", "folder"], default=None
    )
    p_search.add_argument("--json", dest="json_output", action="store_true")
    p_search.set_defaults(func=_cmd_search)

    p_status = subparsers.add_parser("status", help="Show bundle status.")
    p_status.add_argument("--bundle", default=str(DEFAULT_OUTPUT))
    p_status.add_argument("--json", dest="json_output", action="store_true")
    p_status.set_defaults(func=_cmd_status)

    p_mcp = subparsers.add_parser("mcp", help="Serve the bundle over MCP (stdio).")
    p_mcp.add_argument("--bundle", default=str(DEFAULT_OUTPUT))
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
