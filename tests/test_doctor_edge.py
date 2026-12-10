"""Edge cases for doctor diagnostics."""

from __future__ import annotations

from pathlib import Path

from okfoo.doctor import run_checks


def test_doctor_invalid_manifest_fails(tmp_path: Path) -> None:
    manifest = tmp_path / "okf-base.yaml"
    manifest.write_text("base: []\n", encoding="utf-8")
    checks = run_checks(
        tmp_path, manifest=manifest, bundle=tmp_path / ".okf" / "knowledge"
    )
    assert next(check for check in checks if check.name == "manifest").status == "fail"


def test_doctor_empty_bundle_and_invalid_vector(tmp_path: Path, bundle: Path) -> None:
    empty = tmp_path / "empty"
    empty.mkdir()
    checks = run_checks(empty, manifest=bundle / "okf-base.yaml", bundle=empty)
    assert next(check for check in checks if check.name == "bundle").status == "warn"

    index = tmp_path / "vector.json"
    index.write_text("{", encoding="utf-8")
    checks = run_checks(
        bundle,
        manifest=bundle / "okf-base.yaml",
        bundle=bundle,
        index_path=index,
    )
    assert next(check for check in checks if check.name == "vector").status == "warn"


def test_doctor_detects_hook_and_stale_concepts(bundle: Path) -> None:
    hook = bundle / ".git" / "hooks" / "post-commit"
    hook.parent.mkdir(parents=True)
    hook.write_text("#!/bin/sh\n# Installed by okfoo\n", encoding="utf-8")
    (bundle / "stale.md").write_text(
        "---\ntype: Note\ntitle: Stale\nstale_after: 2000-01-01\n---\n\nold\n",
        encoding="utf-8",
    )
    checks = run_checks(bundle, manifest=bundle / "okf-base.yaml", bundle=bundle)
    by_name = {check.name: check for check in checks}
    assert by_name["git-hook"].status == "ok"
    assert by_name["staleness"].status == "warn"


def test_doctor_survives_missing_importlib(bundle: Path, monkeypatch) -> None:
    def broken(_name):
        raise ImportError("broken")

    monkeypatch.setattr("okfoo.doctor.importlib.util.find_spec", broken)
    checks = run_checks(bundle, manifest=bundle / "okf-base.yaml", bundle=bundle)
    assert "extras" in {check.name for check in checks}
