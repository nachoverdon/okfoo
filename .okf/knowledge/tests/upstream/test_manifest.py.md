---
type: Source
title: test_manifest.py
description: Source file tests/upstream/test_manifest.py (python).
resource: /tests/upstream/test_manifest.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /tests/upstream/test_manifest.py
  title: tests/upstream/test_manifest.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: 45ff1e9ca48741a5e30201d13f745c2ac64f8d273cf68e6ec87a2ce16cbd4cb7
okf_id: okf_9e48b38dccdc5e9827444a42844cb08f
---

# Overview

Auto-generated concept for `tests/upstream/test_manifest.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/upstream/test_manifest.py` |
| Bytes | 22964 |
| Lines | 579 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `TestCoerceLevel` | 16 |
| method | `TestCoerceLevel.test_false_becomes_off` | 17 |
| method | `TestCoerceLevel.test_true_becomes_warn` | 20 |
| method | `TestCoerceLevel.test_valid_string_off` | 23 |
| method | `TestCoerceLevel.test_valid_string_warn` | 26 |
| method | `TestCoerceLevel.test_valid_string_error` | 29 |
| method | `TestCoerceLevel.test_invalid_value_raises` | 32 |
| class | `TestLoadManifestErrors` | 42 |
| method | `TestLoadManifestErrors.test_missing_file_raises` | 43 |
| method | `TestLoadManifestErrors.test_invalid_yaml_raises` | 47 |
| method | `TestLoadManifestErrors.test_missing_base_key_raises` | 53 |
| method | `TestLoadManifestErrors.test_empty_roots_raises` | 59 |
| method | `TestLoadManifestErrors.test_missing_log_in_reserved_files_raises` | 69 |
| method | `TestLoadManifestErrors.test_required_optional_overlap_raises` | 81 |
| method | `TestLoadManifestErrors.test_values_suffix_for_undeclared_property_raises` | 99 |
| method | `TestLoadManifestErrors.test_invalid_hygiene_value_raises` | 118 |
| class | `TestParseTypeConfigErrors` | 137 |
| method | `TestParseTypeConfigErrors._write` | 138 |
| method | `TestParseTypeConfigErrors.test_profile_not_a_mapping_raises` | 150 |
| method | `TestParseTypeConfigErrors.test_types_not_a_mapping_raises` | 155 |
| method | `TestParseTypeConfigErrors.test_type_config_not_a_mapping_raises` | 160 |
| method | `TestParseTypeConfigErrors.test_required_not_a_list_raises` | 165 |
| method | `TestParseTypeConfigErrors.test_optional_not_a_list_raises` | 172 |
| method | `TestParseTypeConfigErrors.test_values_not_a_list_raises` | 182 |
| method | `TestParseTypeConfigErrors.test_aliases_not_a_list_raises` | 193 |
| class | `TestLoadManifestSuccess` | 210 |
| method | `TestLoadManifestSuccess.test_minimal_manifest_loads` | 211 |
| method | `TestLoadManifestSuccess.test_profile_manifest_loads` | 218 |
| method | `TestLoadManifestSuccess.test_journal_entry_has_no_controlled_values` | 225 |
| method | `TestLoadManifestSuccess.test_decision_controlled_values_loaded` | 234 |
| method | `TestLoadManifestSuccess.test_decision_aliases_loaded` | 245 |
| method | `TestLoadManifestSuccess.test_hygiene_manifest_loads` | 251 |
| method | `TestLoadManifestSuccess.test_yaml_bool_off_coerced` | 257 |
| method | `TestLoadManifestSuccess.test_external_refs_loaded` | 272 |
| class | `TestLoadManifestExcludePatterns` | 292 |
| method | `TestLoadManifestExcludePatterns._write` | 293 |
| method | `TestLoadManifestExcludePatterns.test_exclude_patterns_loaded` | 306 |
| method | `TestLoadManifestExcludePatterns.test_no_exclude_patterns_defaults_to_empty` | 314 |
| method | `TestLoadManifestExcludePatterns.test_invalid_exclude_patterns_raises` | 319 |
| method | `TestLoadManifestExcludePatterns.test_exclude_patterns_non_string_element_raises` | 324 |
| class | `TestLoadManifestSplitConfig` | 335 |
| method | `TestLoadManifestSplitConfig._write` | 336 |
| method | `TestLoadManifestSplitConfig.test_absent_split_block_defaults` | 349 |
| method | `TestLoadManifestSplitConfig.test_full_split_block_loads` | 358 |
| method | `TestLoadManifestSplitConfig.test_split_block_without_tau_defaults_to_015` | 374 |
| method | `TestLoadManifestSplitConfig.test_tau_zero_raises` | 380 |
| method | `TestLoadManifestSplitConfig.test_tau_one_raises` | 385 |
| method | `TestLoadManifestSplitConfig.test_tau_negative_raises` | 390 |
| method | `TestLoadManifestSplitConfig.test_tau_above_one_raises` | 395 |
| method | `TestLoadManifestSplitConfig.test_tau_non_numeric_raises` | 400 |
| method | `TestLoadManifestSplitConfig.test_tau_bool_raises` | 405 |
| method | `TestLoadManifestSplitConfig.test_split_not_a_mapping_raises` | 410 |
| method | `TestLoadManifestSplitConfig.test_min_lines_negative_raises` | 415 |
| method | `TestLoadManifestSplitConfig.test_min_lines_non_int_raises` | 420 |
| method | `TestLoadManifestSplitConfig.test_min_lines_bool_raises` | 425 |
| method | `TestLoadManifestSplitConfig.test_exempt_types_not_a_list_raises` | 430 |
| method | `TestLoadManifestSplitConfig.test_exempt_types_non_string_element_raises` | 435 |
| method | `TestLoadManifestSplitConfig.test_exempt_paths_not_a_list_raises` | 440 |
| method | `TestLoadManifestSplitConfig.test_exempt_paths_non_string_element_raises` | 445 |
| function | `_write_versioned_manifest` | 456 |
| class | `TestOkfVersion` | 473 |
| method | `TestOkfVersion.test_01_accepted_with_info_message` | 474 |
| method | `TestOkfVersion.test_02_accepted_no_info_message` | 482 |
| method | `TestOkfVersion.test_03_accepted_no_info_message` | 490 |
| method | `TestOkfVersion.test_01_info_message_names_03_as_current` | 498 |
| method | `TestOkfVersion.test_unknown_version_raises` | 504 |
| method | `TestOkfVersion.test_absent_key_no_error_no_message` | 509 |
| class | `TestResolvedOkfVersion` | 529 |
| method | `TestResolvedOkfVersion.test_absent_resolves_to_02` | 530 |
| method | `TestResolvedOkfVersion.test_01_resolves_to_01` | 545 |
| method | `TestResolvedOkfVersion.test_02_resolves_to_02` | 549 |
| method | `TestResolvedOkfVersion.test_03_resolves_to_03` | 553 |
| class | `TestUntypedMarkdownLevel` | 558 |
| method | `TestUntypedMarkdownLevel._manifest` | 559 |
| method | `TestUntypedMarkdownLevel.test_defaults_to_warn` | 564 |
| method | `TestUntypedMarkdownLevel.test_error_level_parsed` | 569 |
| method | `TestUntypedMarkdownLevel.test_invalid_value_raises` | 576 |

## API Documentation

````text
[module] test_manifest

Tests for OKF manifest loading and validation.
````

## Content

Excerpt of `tests/upstream/test_manifest.py` (captured at generation).

```python
"""Tests for OKF manifest loading and validation."""

from __future__ import annotations

from pathlib import Path

import pytest

from okfoo.manifest import ManifestError, RootConfig, _coerce_level, load_manifest

# ---------------------------------------------------------------------------
# _coerce_level
# ---------------------------------------------------------------------------


class TestCoerceLevel:
    def test_false_becomes_off(self) -> None:
        assert _coerce_level(False, "broken_links") == "off"

    def test_true_becomes_warn(self) -> None:
        assert _coerce_level(True, "broken_links") == "warn"

    def test_valid_string_off(self) -> None:
        assert _coerce_level("off", "split_candidates") == "off"

    def test_valid_string_warn(self) -> None:
        assert _coerce_level("warn", "split_candidates") == "warn"

    def test_valid_string_error(self) -> None:
        assert _coerce_level("error", "split_candidates") == "error"

    def test_invalid_value_raises(self) -> None:
        with pytest.raises(ManifestError, match="key"):
            _coerce_level("invalid", "key")


# ---------------------------------------------------------------------------
# load_manifest — errors
# ---------------------------------------------------------------------------


class TestLoadManifestErrors:
    def test_missing_file_raises(self, tmp_path: Path) -> None:
        with pytest.raises(ManifestError, match="Cannot read"):
            load_manifest(tmp_path / "nonexistent.yaml")

    def test_invalid_yaml_raises(self, tmp_path: Path) -> None:
        f = tmp_path / "bad.yaml"
        f.write_text("key: [unclosed\n", encoding="utf-8")
        with pytest.raises(ManifestError, match="Invalid YAML"):
            load_manifest(f)

    def test_missing_base_key_raises(self, tmp_path: Path) -> None:
        f = tmp_path / "m.yaml"
        f.write_text("okf_version: '0.1'\n", encoding="utf-8")
        with pytest.raises(ManifestError, match="'base' absent"):
            load_manifest(f)

    def test_empty_roots_raises(self, tmp_path: Path) -> None:
        f = tmp_path / "m.yaml"
        f.write_text(
            "base:\n  roots: []\n  reserved_files:\n"
            "    index: index.md\n    log: log.md\n",
            encoding="utf-8",
        )
        with pytest.raises(ManifestError, match="roots must be a non-empty list"):
            load_manifest(f)

    def test_missing_log_in_reserved_files_raises(self, tmp_path: Path) -> None:
        root = tmp_path / "root"
        root.mkdir()
        f = tmp_path / "m.yaml"
        f.write_text(
            f"base:\n  roots:\n    - path: '{root.as_posix()}'\n"
            "  reserved_files:\n    index: index.md\n",
            encoding="utf-8",
        )
        with pytest.raises(ManifestError, match="'index' and 'log'"):
            load_manifest(f)

    def test_required_optional_overlap_raises(self, tmp_path: Path) -> None:
        root = tmp_path / "root"
        root.mkdir()
        f = tmp_path / "m.yaml"
        f.write_text(
            f"base:\n  roots:\n    - path: '{root.as_posix()}'\n"
            "  reserved_files:\n    index: index.md\n    log: log.md\n"
            "profile:\n  types:\n    Decision:\n"
            "      required: [type, statut]\n"
            "      optional: [statut]\n"
            "      statut_values: [Accepté]\n"
            "      aliases: []\n"
            "  date_fields: []\n",
            encoding="utf-8",
        )
        with pytest.raises(ManifestError, match="required and optional"):
            load_manifest(f)

    def test_values_suffix_for_undeclared_property_raises(self, tmp_path: Path) -> None:
        root = tmp_path / "root"
        root.mkdir()
        f = tmp_path / "m.yaml"
        # "statut" is not in required nor optional — statut_values is invalid.
        f.write_text(
            f"base:\n  roots:\n    - path: '{root.as_posix()}'\n"
            "  reserved_files:\n    index: index.md\n    log: log.md\n"
            "profile:\n  types:\n    Decision:\n"
            "      required: [type]\n"
            "      optional: []\n"
            "      statut_values: [Accepté]\n"
            "      aliases: []\n"
            "  date_fields: []\n",
            encoding="utf-8",
        )
        with pytest.raises(ManifestError, match="undeclared"):
            load_manifest(f)

    def test_invalid_hygiene_value_raises(self, tmp_path: Path) -> None:
        root = tmp_path / "root"
        root.mkdir()
        f = tmp_path / "m.yaml"
        f.write_text(
            f"base:\n  roots:\n    - path: '{root.as_posix()}'\n"
            "  reserved_files:\n    index: index.md\n    log: log.md\n"
            "hygiene:\n  broken_links: maybe\n",
            encoding="utf-8",
        )
        with pytest.raises(ManifestError, match="broken_links"):
            load_manifest(f)


# ---------------------------------------------------------------------------
# load_manifest — profile/type structural errors
# ---------------------------------------------------------------------------


class TestParseTypeConfigErrors:
    def _write(self, tmp_path: Path, profile_yaml: str) -> Path:
        root = tmp_path / "root"
        root.mkdir()
        f = tmp_path / "m.yaml"
        f.write_text(
            f"base:\n  roots:\n    - path: '{root.as_posix()}'\n"
            "  reserved_files:\n    index: index.md\n    log: log.md\n"
            f"{profile_yaml}",
            encoding="utf-8",
        )
        return f

    def test_profile_not_a_mapping_raises(self, tmp_path: Path) -> None:
        f = self._write(tmp_path, "profile: not-a-mapping\n")
        with pytest.raises(ManifestError, match="profile must be a mapping"):
            load_manifest(f)

    def test_types_not_a_mapping_raises(self, tmp_path: Path) -> None:
        f = self._write(tmp_path, "profile:\n  types: not-a-mapping\n")
        with pytest.raises(ManifestError, match="profile.types must be a mapping"):
            load_manifest(f)

    def test_type_config_not_a_mapping_raises(self, tmp_path: Path) -> None:
        f = self._write(tmp_path, "profile:\n  types:\n    Decision: not-a-mapping\n")
        with pytest.raises(ManifestError, match="must be a mapping"):
            load_manifest(f)

    def test_required_not_a_list_raises(self, tmp_path: Path) -> None:
        f = self._write(
            tmp_path, "profile:\n  types:\n    Decision:\n      required: not-a-list\n"
        )
        with pytest.raises(ManifestError, match="required must be a list"):
            load_manifest(f)

    def test_optional_not_a_list_raises(self, tmp_path: Path) -> None:
        f = self._write(
            tmp_path,
            "profile:\n  types:\n    Decision:\n"
            "      required: [type]\n"
            "      optional: not-a-list\n",
        )
        with pytest.raises(ManifestError, match="optional must be a list"):
            load_manifest(f)

    def test_values_not_a_list_raises(self, tmp_path: Path) -> None:
        f = self._write(
            tmp_path,
            "profile:\n  types:\n    Decision:\n"
            "      required: [type, statut]\n"
            "      optional: []\n"
            "      statut_values: not-a-list\n",
        )
        with pytest.raises(ManifestError, match="statut_values must be a list"):
            load_manifest(f)

    def test_aliases_not_a_list_raises(self, tmp_path: Path) -> None:
        f = self._write(
            tmp_path,
            "profile:\n  types:\n    Decision:\n"
            "      required: [type]\n"
            "      optional: []\n"
            "      aliases: not-a-list\n",
        )
        with pytest.raises(ManifestError, match="aliases must be a list"):
            load_manifest(f)


# ---------------------------------------------------------------------------
# load_manifest — success
# ---------------------------------------------------------------------------


class TestLoadManifestSuccess:
    def test_minimal_manifest_loads(self, minimal_manifest: tuple[Path, Path]) -> None:
        manifest_path, root = minimal_manifest
        m = load_manifest(manifest_path)
        assert m.base.roots == [RootConfig(path=root, exclude_patterns=[])]
        assert m.profile is None
        assert m.hygiene is None

    def test_profile_manifest_loads(self, profile_manifest: tuple[Path, Path]) -> None:
        manifest_path, _ = profile_manifest
        m = load_manifest(manifest_path)
        assert m.profile is not None
        assert "Decision" in m.profile.types
        assert "JournalEntry" in m.profile.types

    def test_journal_entry_has_no_controlled_values(
        self, profile_manifest: tuple[Path, Path]
    ) -> None:
        manifest_path, _ = profile_manifest
        m = load_manifest(manifest_path)
        assert m.profile is not None
        je = m.profile.types["JournalEntry"]
        assert je.controlled_values == {}

    def test_decision_controlled_values_loaded(
        self, profile_manifest: tuple[Path, Path]
    ) -> None:
        manifest_path, _ = profile_manifest
        m = load_manifest(manifest_path)
        assert m.profile is not None
        decision = m.profile.types["Decision"]
        assert decision.controlled_values == {
            "statut": ["Accepté", "Proposé", "Déprécié"]
        }

    def test_decision_aliases_loaded(self, profile_manifest: tuple[Path, Path]) -> None:
        manifest_path, _ = profile_manifest
        m = load_manifest(manifest_path)
        assert m.profile is not None
        assert "adr" in m.profile.types["Decision"].aliases

    def test_hygiene_manifest_loads(self, hygiene_manifest: tuple[Path, Path]) -> None:
        manifest_path, _ = hygiene_manifest
        m = load_manifest(manifest_path)
        assert m.hygiene is not None
        assert m.hygiene.broken_links == "warn"

    def test_yaml_bool_off_coerced(self, tmp_path: Path) -> None:
        root = tmp_path / "root"
        root.mkdir()
        f = tmp_path / "m.yaml"
        # PyYAML parses YAML `off` as Python False; _coerce_level maps it to "off"
        f.write_text(
            f"base:\n  roots:\n    - path: '{root.as_posix()}'\n"
            "  reserved_files:\n    index: index.md\n    log: log.md\n"
            "hygiene:\n  broken_links: 'off'\n",
            encoding="utf-8",
        )
        m = load_manifest(f)
        assert m.hygiene is not None
        assert m.hygiene.broken_links == "off"

    def test_external_refs_loaded(self, tmp_path: Path) -> None:
        root = tmp_path / "root"
        root.mkdir()
        f = tmp_path / "m.yaml"
        f.write_text(
            f"base:\n  roots:\n    - path: '{root.as_posix()}'\n"
            "  reserved_files:\n    index: index.md\n    log: log.md\n"
            "  link_resolution:\n    external_refs: [Wikipedia, GitHub]\n",
            encoding="utf-8",
        )
        m = load_manifest(f)
        assert "wikipedia" in m.base.external_refs
        assert "github" in m.base.external_refs


# ---------------------------------------------------------------------------
# load_manifest — exclude_patterns
# ---------------------------------------------------------------------------


class TestLoadManifestExcludePatterns:
    def _write(self, tmp_path: Path, patterns_yaml: str) -> Path:
        root = tmp_path / "root"
        root.mkdir()
        f = tmp_path / "m.yaml"
        patterns_block = f"      {patterns_yaml}" if patterns_yaml else ""
        f.write_text(
            f"base:\n  roots:\n    - path: '{root.as_posix()}'\n"
            f"{patterns_block}"
            "  reserved_files:\n    index: index.md\n    log: log.md\n",
            encoding="utf-8",
        )
        return f

    def test_exclude_patterns_loaded(self, tmp_path: Path) -> None:
        f = self._write(
            tmp_path,
            "exclude_patterns:\n        - .venv/**\n        - src/**/data/**\n",
        )
        m = load_manifest(f)
        assert m.base.roots[0].exclude_patterns == [".venv/**", "src/**/data/**"]

    def test_no_exclude_patterns_defaults_to_empty(self, tmp_path: Path) -> None:
        f = self._write(tmp_path, "")
        m = load_manifest(f)
        assert m.base.roots[0].exclude_patterns == []

    def test_invalid_exclude_patterns_raises(self, tmp_path: Path) -> None:
        f = self._write(tmp_path, "exclude_patterns: not-a-list\n")
        with pytest.raises(ManifestError, match="exclude_patterns must be a list"):
            load_manifest(f)

    def test_exclude_patterns_non_string_element_raises(self, tmp_path: Path) -> None:
        f = self._write(tmp_path, "exclude_patterns:\n        - 42\n")
        with pytest.raises(ManifestError, match="exclude_patterns must be a list"):
            load_manifest(f)


# ---------------------------------------------------------------------------
# load_manifest — hygiene.split (S202 SplitConfig)
# ---------------------------------------------------------------------------


class TestLoadManifestSplitConfig:
    def _write(self, tmp_path: Path, split_yaml: str) -> Path:
        root = tmp_path / "root"
        root.mkdir()
        f = tmp_path / "m.yaml"
        f.write_text(
            f"base:\n  roots:\n    - path: '{root.as_posix()}'\n"
            "  reserved_files:\n    index: index.md\n    log: log.md\n"
            "hygiene:\n"
            f"{split_yaml}",
            encoding="utf-8",
        )
        return f

    def test_absent_split_block_defaults(self, tmp_path: Path) -> None:
        f = self._write(tmp_path, "  broken_links: warn\n")
        m = load_manifest(f)
        assert m.hygiene is not None
        assert m.hygiene.split.min_lines == 0
        assert m.hygiene.split.exempt_types == frozenset()
        assert m.hygiene.split.exempt_paths == []
        assert m.hygiene.split.tau == 0.15

    def test_full_split_block_loads(self, tmp_path: Path) -> None:
        f = self._write(
            tmp_path,
            "  split:\n"
            "    min_lines: 30\n"
            "    exempt_types: [JournalEntry, Meeting]\n"
            "    exempt_paths: ['archive/**']\n"
            "    tau: 0.2\n",
        )
        m = load_manifest(f)
        assert m.hygiene is not None
        assert m.hygiene.split.min_lines == 30
        assert m.hygiene.split.exempt_types == frozenset({"JournalEntry", "Meeting"})
        assert m.hygiene.split.exempt_paths == ["archive/**"]
        assert m.hygiene.split.tau == 0.2

    def test_split_block_without_tau_defaults_to_015(self, tmp_path: Path) -> None:
        f = self._write(tmp_path, "  split:\n    min_lines: 30\n")
        m = load_manifest(f)
        assert m.hygiene is not None
        assert m.hygiene.split.tau == 0.15

    def test_tau_zero_raises(self, tmp_path: Path) -> None:
        f = self._write(tmp_path, "  split:\n    tau: 0\n")
        with pytest.raises(ManifestError, match="tau must be a number in the open"):
            load_manifest(f)

    def test_tau_one_raises(self, tmp_path: Path) -> None:
        f = self._write(tmp_path, "  split:\n    tau: 1\n")
        with pytest.raises(ManifestError, match="tau must be a number in the open"):
            load_manifest(f)

    def test_tau_negative_raises(self, tmp_path: Path) -> None:
        f = self._write(tmp_path, "  split:\n    tau: -0.1\n")
        with pytest.raises(ManifestError, match="tau must be a number in the open"):
            load_manifest(f)

    def test_tau_above_one_raises(self, tmp_path: Path) -> None:
        f = self._write(tmp_path, "  split:\n    tau: 1.5\n")
        with pytest.raises(ManifestError, match="tau must be a number in the open"):
            load_manifest(f)

    def test_tau_non_numeric_raises(self, tmp_path: Path) -> None:
        f = self._write(tmp_path, "  split:\n    tau: 'high'\n")
        with pytest.raises(ManifestError, match="tau must be a number in the open"):
            load_manifest(f)

    def test_tau_bool_raises(self, tmp_path: Path) -> None:
        f = self._write(tmp_path, "  split:\n    tau: true\n")
        with pytest.raises(ManifestError, match="tau must be a number in the open"):
            load_manifest(f)

    def test_split_not_a_mapping_raises(self, tmp_path: Path) -> None:
        f = self._write(tmp_path, "  split: not-a-mapping\n")
        with pytest.raises(ManifestError, match="hygiene.split must be a mapping"):
            load_manifest(f)

    def test_min_lines_negative_raises(self, tmp_path: Path) -> None:
        f = self._write(tmp_path, "  split:\n    min_lines: -1\n")
        with pytest.raises(ManifestError, match="min_lines must be a non-negative"):
            load_manifest(f)

    def test_min_lines_non_int_raises(self, tmp_path: Path) -> None:
        f = self._write(tmp_path, "  split:\n    min_lines: 'thirty'\n")
        with pytest.raises(ManifestError, match="min_lines must be a non-negative"):
            load_manifest(f)

    def test_min_lines_bool_raises(self, tmp_path: Path) -> None:
        f = self._write(tmp_path, "  split:\n    min_lines: true\n")
        with pytest.raises(ManifestError, match="min_lines must be a non-negative"):
            load_manifest(f)

    def test_exempt_types_not_a_list_raises(self, tmp_path: Path) -> None:
        f = self._write(tmp_path, "  split:\n    exempt_types: not-a-list\n")
        with pytest.raises(ManifestError, match="exempt_types must be a list"):
            load_manifest(f)

    def test_exempt_types_non_string_element_raises(self, tmp_path: Path) -> None:
        f = self._write(tmp_path, "  split:\n    exempt_types:\n      - 42\n")
        with pytest.raises(ManifestError, match="exempt_types must be a list"):
            load_manifest(f)

    def test_exempt_paths_not_a_list_raises(self, tmp_path: Path) -> None:
        f = self._write(tmp_path, "  split:\n    exempt_paths: not-a-list\n")
        with pytest.raises(ManifestError, match="exempt_paths must be a list"):
            load_manifest(f)

    def test_exempt_paths_non_string_element_raises(self, tmp_path: Path) -> None:
        f = self._write(tmp_path, "  split:\n    exempt_paths:\n      - 42\n")
        with pytest.raises(ManifestError, match="exempt_paths must be a list"):
            load_manifest(f)


# ---------------------------------------------------------------------------
# okf_version
# ---------------------------------------------------------------------------


def _write_versioned_manifest(tmp_path: Path, version: str) -> Path:
    root = tmp_path / "root"
    root.mkdir(exist_ok=True)
    f = tmp_path / "m.yaml"
    f.write_text(
        f"okf_version: '{version}'\n"
        "base:\n"
        "  roots:\n"
        f"    - path: '{root.as_posix()}'\n"
        "  reserved_files:\n"
        "    index: index.md\n"
        "    log: log.md\n",
        encoding="utf-8",
    )
    return f


class TestOkfVersion:
    def test_01_accepted_with_info_message(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        f = _write_versioned_manifest(tmp_path, "0.1")
        manifest = load_manifest(f)
        assert manifest.okf_version == "0.1"
        assert "manifest targets OKF 0.1" in capsys.readouterr().err

    def test_02_accepted_no_info_message(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        f = _write_versioned_manifest(tmp_path, "0.2")
        manifest = load_manifest(f)
        assert manifest.okf_version == "0.2"
        assert capsys.readouterr().err == ""

    def test_03_accepted_no_info_message(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        f = _write_versioned_manifest(tmp_path, "0.3")
        manifest = load_manifest(f)
        assert manifest.okf_version == "0.3"
        assert capsys.readouterr().err == ""

    def test_01_info_message_names_03_as_current(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
```
