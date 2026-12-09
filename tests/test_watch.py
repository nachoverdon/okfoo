"""Tests for the polling watcher."""

from __future__ import annotations

import os
from pathlib import Path

from okfoo.watch import fingerprint, watch


def test_fingerprint_changes_with_content(tmp_path: Path) -> None:
    (tmp_path / "a.py").write_text("x = 1\n", encoding="utf-8")
    first = fingerprint(tmp_path)
    assert fingerprint(tmp_path) == first

    path = tmp_path / "a.py"
    path.write_text("x = 2\n", encoding="utf-8")
    os.utime(path, (1, 1))
    assert fingerprint(tmp_path) != first

    (tmp_path / "b.py").write_text("y = 3\n", encoding="utf-8")
    assert fingerprint(tmp_path) != first


def test_watch_once_generates_bundle(tmp_path: Path) -> None:
    (tmp_path / "app.py").write_text("def run():\n    pass\n", encoding="utf-8")
    reports = []
    watch(
        tmp_path,
        output=Path(".okf/knowledge"),
        once=True,
        quiet=True,
        on_change=reports.append,
    )
    assert reports
    assert (tmp_path / ".okf" / "knowledge" / "app.py.md").exists()
