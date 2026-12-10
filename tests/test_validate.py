"""Integration tests for the vendored OKF v0.3 validator."""

from __future__ import annotations

from pathlib import Path

from okfoo.validate import run_validate


def test_conformant_bundle_passes(bundle: Path) -> None:
    errors, code = run_validate(bundle / "okf-base.yaml", [bundle])
    assert code == 0
    assert not [e for e in errors if e.severity == "error"]


def test_missing_type_fails(bundle: Path) -> None:
    (bundle / "bad.md").write_text("---\ntitle: Bad\n---\n\nbody\n", encoding="utf-8")
    errors, code = run_validate(bundle / "okf-base.yaml", [bundle])
    assert code == 1
    assert any(e.code == "F002" for e in errors)


def test_invalid_frontmatter_fails(bundle: Path) -> None:
    (bundle / "bad.md").write_text("---\ntype: [\n---\n\nbody\n", encoding="utf-8")
    errors, code = run_validate(bundle / "okf-base.yaml", [bundle])
    assert code == 1
    assert any(e.code == "F001" for e in errors)


def test_status_vocabulary_violation_is_profile_error(bundle: Path) -> None:
    (bundle / "one.md").write_text(
        "---\ntype: Note\nstatus: wip\n---\n\nbody\n", encoding="utf-8"
    )
    errors, code = run_validate(bundle / "okf-base.yaml", [bundle])
    # The manifest declares status_values, so a value outside the vocabulary is
    # a profile violation (not an OKF core violation).
    assert code == 1
    assert any(e.tier == "profile" for e in errors)


def test_diagnostic_paths_use_posix(bundle: Path) -> None:
    nested = bundle / "nested"
    nested.mkdir()
    (nested / "bad.md").write_text("---\ntitle: Bad\n---\n\nbody\n", encoding="utf-8")
    errors, _ = run_validate(bundle / "okf-base.yaml", [bundle])
    assert any(error.file == "nested/bad.md" for error in errors)


def test_dot_paths_skipped_on_v03(bundle: Path) -> None:
    dot = bundle / ".drafts"
    dot.mkdir()
    (dot / "draft.md").write_text("no frontmatter\n", encoding="utf-8")
    errors, code = run_validate(bundle / "okf-base.yaml", [bundle])
    assert code == 0
    assert all(".drafts" not in e.file for e in errors)
