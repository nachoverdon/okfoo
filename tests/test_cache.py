"""Tests for the validation result cache."""

from __future__ import annotations

import os
from pathlib import Path

from okfoo.cache import cache_key, run_validate_cached
from okfoo.validate import run_validate


def test_validation_cache_hits_and_invalidates(
    bundle: Path, tmp_path: Path, monkeypatch
) -> None:
    manifest = bundle / "okf-base.yaml"
    cache_path = tmp_path / "cache.json"
    calls = {"count": 0}

    def counting(manifest_path, targets, vault_index=None):
        calls["count"] += 1
        return run_validate(manifest_path, targets, vault_index=vault_index)

    monkeypatch.setattr("okfoo.cache.run_validate", counting)

    first, first_code = run_validate_cached(manifest, [bundle], cache_path=cache_path)
    second, second_code = run_validate_cached(manifest, [bundle], cache_path=cache_path)
    assert calls["count"] == 1
    assert first_code == second_code
    assert [(d.code, d.file) for d in first] == [(d.code, d.file) for d in second]
    assert cache_path.exists()

    path = bundle / "one.md"
    path.write_text(
        "---\ntype: Note\ntitle: One\n---\n\nchanged body\n", encoding="utf-8"
    )
    os.utime(path, (1, 1))
    run_validate_cached(manifest, [bundle], cache_path=cache_path)
    assert calls["count"] == 2


def test_validation_cache_bypass(bundle: Path, tmp_path: Path, monkeypatch) -> None:
    manifest = bundle / "okf-base.yaml"
    cache_path = tmp_path / "cache.json"
    calls = {"count": 0}

    def counting(manifest_path, targets, vault_index=None):
        calls["count"] += 1
        return run_validate(manifest_path, targets, vault_index=vault_index)

    monkeypatch.setattr("okfoo.cache.run_validate", counting)
    run_validate_cached(manifest, [bundle], cache_path=cache_path)
    run_validate_cached(manifest, [bundle], cache_path=cache_path, use_cache=False)
    assert calls["count"] == 2


def test_cache_key_changes_with_manifest(bundle: Path) -> None:
    manifest = bundle / "okf-base.yaml"
    first = cache_key(manifest, [bundle])
    manifest.write_text(
        manifest.read_text(encoding="utf-8") + "\n# changed\n", encoding="utf-8"
    )
    assert cache_key(manifest, [bundle]) != first
