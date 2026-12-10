"""Edge cases for the validation cache."""

from __future__ import annotations

from pathlib import Path

from okfoo.cache import MAX_ENTRIES, ValidationCache, cache_key
from okfoo.validate import Diagnostic


def _diagnostic() -> Diagnostic:
    return Diagnostic("F002", "core", "error", "x.md", "missing type")


def test_cache_key_handles_missing_or_odd_targets(tmp_path: Path) -> None:
    missing_manifest = tmp_path / "missing.yaml"
    file_target = tmp_path / "one.md"
    file_target.write_text("x", encoding="utf-8")
    missing_target = tmp_path / "nope"
    key = cache_key(missing_manifest, [file_target, missing_target])
    assert len(key) == 64


def test_cache_ignores_corrupt_payloads(tmp_path: Path) -> None:
    path = tmp_path / "cache.json"
    path.write_text("[]", encoding="utf-8")
    assert ValidationCache(path).get("x") is None
    path.write_text('{"version": 999, "entries": {}}', encoding="utf-8")
    assert ValidationCache(path).get("x") is None


def test_cache_get_rejects_malformed_entries(tmp_path: Path) -> None:
    cache = ValidationCache(tmp_path / "cache.json")
    assert cache.get("missing") is None
    cache._entries["no-diagnostics"] = {"code": 0}
    assert cache.get("no-diagnostics") is None
    cache._entries["bad-diagnostic"] = {"diagnostics": [{"code": "x"}], "code": 0}
    assert cache.get("bad-diagnostic") is None
    cache._entries["bad-code"] = {"diagnostics": [], "code": "0"}
    assert cache.get("bad-code") is None
    cache._entries["ok"] = {"diagnostics": [], "code": 0}
    assert cache.get("ok") == ([], 0)


def test_cache_evicts_old_entries(tmp_path: Path) -> None:
    cache = ValidationCache(tmp_path / "cache.json")
    for index in range(MAX_ENTRIES + 1):
        cache.put(
            f"k{index}",
            diagnostics=[_diagnostic()],
            code=0,
            manifest=tmp_path / "okf-base.yaml",
            targets=[tmp_path],
        )
    assert len(cache._entries) == MAX_ENTRIES
