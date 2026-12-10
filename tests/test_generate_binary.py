"""Tests for content-sniffed binary files."""

from __future__ import annotations

from pathlib import Path

from okfoo.generate import generate, scan_files


def test_scan_files_skips_binary_with_nul_bytes(tmp_path: Path) -> None:
    (tmp_path / "keep.py").write_text("x = 1\n", encoding="utf-8")
    binary = tmp_path / "capture.dat"
    binary.write_bytes(b"header\x00\x01\x02payload")

    sources, skipped = scan_files(tmp_path)
    assert {source.relative.as_posix() for source in sources} == {"keep.py"}
    assert binary in skipped


def test_generate_does_not_write_binary_concepts(tmp_path: Path) -> None:
    (tmp_path / "keep.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "bad.log").write_bytes(b"line\x00binary")

    report = generate(tmp_path, output=Path(".okf/knowledge"))
    assert (tmp_path / ".okf" / "knowledge" / "keep.py.md").exists()
    assert not (tmp_path / ".okf" / "knowledge" / "bad.log.md").exists()
    assert any(path.name == "bad.log" for path in report.skipped)
