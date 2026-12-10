---
type: Source
title: doctor.py
description: Source file src/okfoo/doctor.py (python).
resource: /src/okfoo/doctor.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T10:44:32+00:00'
sources:
- id: source
  resource: /src/okfoo/doctor.py
  title: src/okfoo/doctor.py
  last_modified: '2026-12-10T10:44:32+00:00'
x-okfoo-source-hash: d32549ac357a5ccc61c410fad24503189cf4c77488c38ca3e89e86187ce1eeec
okf_id: okf_88c8c47c18967af329defcc4259fd764
---

# Overview

Auto-generated concept for `src/okfoo/doctor.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/doctor.py` |
| Bytes | 7044 |
| Lines | 223 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `Check` | 30 |
| method | `Check.failed` | 38 |
| function | `run_checks` | 44 |
| function | `exit_code` | 218 |

## API Documentation

````text
[module] doctor

Health checks for an okfoo installation.

An `okfoo doctor` run turns the implicit assumptions of the other commands
into explicit, machine-readable checks: manifest, bundle, conformance, Git
hook, vector index and staleness.

[class] Check

One diagnostic check.

[method] Check.failed

Return True when the check is a hard failure.

[function] run_checks

Run all health checks.

Args:
    repo: Repository root.
    manifest: Manifest path.
    bundle: Bundle root.
    index_path: Optional vector index path.

Returns:
    Checks in display order.

[function] exit_code

Return 1 when any check hard-fails, else 0.
````

## Content

Excerpt of `src/okfoo/doctor.py` (captured at generation).

```python
"""Health checks for an okfoo installation.

An `okfoo doctor` run turns the implicit assumptions of the other commands
into explicit, machine-readable checks: manifest, bundle, conformance, Git
hook, vector index and staleness.
"""

from __future__ import annotations

import importlib.util
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from beartype import beartype

from okfoo.embeddings import DEFAULT_ONNX_CACHE
from okfoo.generate import git_root
from okfoo.manifest import ManifestError, load_manifest
from okfoo.parser import load_bundle
from okfoo.plugins import get_registry
from okfoo.validate import run_validate
from okfoo.vector import VectorIndexError
from okfoo.vector import status as vector_status

CheckStatus = Literal["ok", "warn", "fail"]


@dataclass(frozen=True)
class Check:
    """One diagnostic check."""

    name: str
    status: CheckStatus
    detail: str

    @property
    def failed(self) -> bool:
        """Return True when the check is a hard failure."""
        return self.status == "fail"


@beartype
def run_checks(
    repo: Path,
    *,
    manifest: Path,
    bundle: Path,
    index_path: Path | None = None,
) -> list[Check]:
    """Run all health checks.

    Args:
        repo: Repository root.
        manifest: Manifest path.
        bundle: Bundle root.
        index_path: Optional vector index path.

    Returns:
        Checks in display order.
    """
    checks: list[Check] = []
    repo = repo.resolve()
    manifest_path = manifest if manifest.is_absolute() else repo / manifest
    bundle_path = bundle if bundle.is_absolute() else repo / bundle

    if not manifest_path.exists():
        checks.append(Check("manifest", "fail", f"missing: {manifest_path}"))
        manifest_obj = None
    else:
        try:
            manifest_obj = load_manifest(manifest_path)
        except ManifestError as exc:
            checks.append(Check("manifest", "fail", str(exc)))
            manifest_obj = None
        else:
            checks.append(
                Check(
                    "manifest",
                    "ok",
                    f"OKF {manifest_obj.resolved_okf_version} at {manifest_path}",
                )
            )
            if manifest_obj.resolved_okf_version == "0.3":
                checks.append(Check("okf-version", "ok", "0.3"))
            else:
                checks.append(
                    Check(
                        "okf-version",
                        "warn",
                        f"manifest targets {manifest_obj.resolved_okf_version}; "
                        "okfoo targets 0.3",
                    )
                )

    if not bundle_path.exists():
        checks.append(
            Check("bundle", "warn", f"missing: {bundle_path} (run 'okfoo sync')")
        )
        concepts = []
    else:
        concepts = load_bundle(bundle_path)
        if concepts:
            checks.append(Check("bundle", "ok", f"{len(concepts)} concepts"))
        else:
            checks.append(Check("bundle", "warn", "no concepts yet (run 'okfoo sync')"))

    def module_available(name: str) -> bool:
        try:
            return importlib.util.find_spec(name) is not None
        except (ImportError, ValueError):
            return False

    docs_extra = all(
        module_available(name) for name in ("pypdf", "docx", "openpyxl", "pptx")
    )
    onnx_extra = all(
        module_available(name)
        for name in ("onnxruntime", "tokenizers", "huggingface_hub")
    )
    semantic_extra = module_available("sentence_transformers")
    checks.append(
        Check(
            "extras",
            "ok",
            f"docs={'yes' if docs_extra else 'no'} "
            f"onnx={'yes' if onnx_extra else 'no'} "
            f"semantic={'yes' if semantic_extra else 'no'}",
        )
    )
    model_cached = (DEFAULT_ONNX_CACHE / "model.onnx").exists() and (
        DEFAULT_ONNX_CACHE / "tokenizer.json"
    ).exists()
    if onnx_extra:
        checks.append(
            Check(
                "model-cache",
                "ok" if model_cached else "warn",
                str(DEFAULT_ONNX_CACHE)
                if model_cached
                else "ONNX model not cached (run 'okfoo vector index --embedder onnx')",
            )
        )
    else:
        checks.append(Check("model-cache", "ok", "optional (onnx extra not installed)"))

    registry = get_registry()
    if registry.errors:
        checks.append(Check("plugins", "warn", "; ".join(registry.errors)))
    else:
        checks.append(
            Check(
                "plugins",
                "ok",
                f"{len(registry.importers)} importers, "
                f"{len(registry.embedders)} embedders, "
                f"{len(registry.tools)} MCP tools",
            )
        )

    if manifest_obj is not None:
        try:
            errors, _ = run_validate(manifest_path, [bundle_path])
        except ManifestError as exc:
            checks.append(Check("conformance", "fail", str(exc)))
        else:
            errs = [e for e in errors if e.severity == "error"]
            warns = [e for e in errors if e.severity == "warning"]
            if errs:
                checks.append(
                    Check(
                        "conformance",
                        "fail",
                        f"{len(errs)} error(s), {len(warns)} warning(s)",
                    )
                )
            elif warns:
                checks.append(Check("conformance", "warn", f"{len(warns)} warning(s)"))
            else:
                checks.append(Check("conformance", "ok", "conformant"))

    hook = git_root(repo) / ".git" / "hooks" / "post-commit"
    if hook.exists() and "Installed by okfoo" in hook.read_text(
        encoding="utf-8", errors="replace"
    ):
        checks.append(Check("git-hook", "ok", "post-commit installed"))
    else:
        checks.append(Check("git-hook", "warn", "not installed (run 'okfoo hook')"))

    if index_path is not None and index_path.exists():
        try:
            info = vector_status(index_path)
        except VectorIndexError as exc:
            checks.append(Check("vector", "warn", str(exc)))
        else:
            checks.append(
                Check(
                    "vector",
                    "ok",
                    f"{info['chunks']} chunks, {info['embedder']}",
                )
            )
    else:
        checks.append(Check("vector", "warn", "no index (run 'okfoo vector index')"))

    stale = [c for c in concepts if c.is_stale]
    if stale:
        checks.append(
            Check("staleness", "warn", f"{len(stale)} concept(s) past stale_after")
        )
    else:
        checks.append(Check("staleness", "ok", "no stale concepts"))

    return checks


@beartype
def exit_code(checks: list[Check]) -> int:
    """Return 1 when any check hard-fails, else 0."""
    return 1 if any(check.failed for check in checks) else 0


__all__ = ["Check", "CheckStatus", "exit_code", "run_checks"]
```
