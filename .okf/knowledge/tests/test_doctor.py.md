---
type: Source
title: test_doctor.py
description: Source file tests/test_doctor.py (python).
resource: /tests/test_doctor.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T10:44:32+00:00'
sources:
- id: source
  resource: /tests/test_doctor.py
  title: tests/test_doctor.py
  last_modified: '2026-12-10T10:44:32+00:00'
x-okfoo-source-hash: 1395031e73528b3c630bb0cc688084060753bcc239a9ef800018cf57579f603b
okf_id: okf_fe6798a510b46d198e34fe2adfb85978
---

# Overview

Auto-generated concept for `tests/test_doctor.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_doctor.py` |
| Bytes | 2338 |
| Lines | 65 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `test_doctor_healthy_bundle` | 10 |
| function | `test_doctor_missing_manifest_fails` | 23 |
| function | `test_doctor_reports_conformance_errors` | 33 |
| function | `test_doctor_warns_on_older_okf_version` | 41 |
| function | `test_doctor_reports_plugin_errors` | 54 |

## API Documentation

````text
[module] test_doctor

Tests for the ``doctor`` health checks.
````

## Content

Excerpt of `tests/test_doctor.py` (captured at generation).

```python
"""Tests for the ``doctor`` health checks."""

from __future__ import annotations

from pathlib import Path

from okfoo.doctor import exit_code, run_checks


def test_doctor_healthy_bundle(bundle: Path) -> None:
    checks = run_checks(bundle, manifest=bundle / "okf-base.yaml", bundle=bundle)
    by_name = {check.name: check for check in checks}
    assert by_name["manifest"].status == "ok"
    assert by_name["bundle"].status == "ok"
    assert by_name["conformance"].status == "ok"
    assert by_name["git-hook"].status == "warn"
    assert by_name["vector"].status == "warn"
    assert "extras" in by_name
    assert "model-cache" in by_name
    assert exit_code(checks) == 0


def test_doctor_missing_manifest_fails(tmp_path: Path) -> None:
    checks = run_checks(
        tmp_path,
        manifest=tmp_path / "missing.yaml",
        bundle=tmp_path / "missing",
    )
    assert any(check.status == "fail" for check in checks)
    assert exit_code(checks) == 1


def test_doctor_reports_conformance_errors(bundle: Path) -> None:
    (bundle / "bad.md").write_text("---\ntype: [\n---\n\nbody\n", encoding="utf-8")
    checks = run_checks(bundle, manifest=bundle / "okf-base.yaml", bundle=bundle)
    conformance = next(check for check in checks if check.name == "conformance")
    assert conformance.status == "fail"
    assert exit_code(checks) == 1


def test_doctor_warns_on_older_okf_version(bundle: Path) -> None:
    manifest = bundle / "okf-base.yaml"
    manifest.write_text(
        manifest.read_text(encoding="utf-8").replace(
            'okf_version: "0.3"', 'okf_version: "0.2"'
        ),
        encoding="utf-8",
    )
    checks = run_checks(bundle, manifest=manifest, bundle=bundle)
    version = next(check for check in checks if check.name == "okf-version")
    assert version.status == "warn"


def test_doctor_reports_plugin_errors(bundle: Path, monkeypatch) -> None:
    class Registry:
        errors = ["broken: boom"]
        importers: dict = {}
        embedders: dict = {}
        tools: dict = {}

    monkeypatch.setattr("okfoo.doctor.get_registry", lambda: Registry())
    checks = run_checks(bundle, manifest=bundle / "okf-base.yaml", bundle=bundle)
    plugins = next(check for check in checks if check.name == "plugins")
    assert plugins.status == "warn"
    assert "boom" in plugins.detail
```
