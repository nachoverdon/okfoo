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
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /tests/test_doctor.py
  title: tests/test_doctor.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: 823c65f2dc1e993dd8b6e5e7a5a45aec4c0f5466ccf4e9272a3e87da880c8886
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
| Bytes | 1757 |
| Lines | 49 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `test_doctor_healthy_bundle` | 10 |
| function | `test_doctor_missing_manifest_fails` | 21 |
| function | `test_doctor_reports_conformance_errors` | 31 |
| function | `test_doctor_warns_on_older_okf_version` | 39 |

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
```
