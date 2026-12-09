---
type: Source
title: test_vault.py
description: Source file tests/upstream/test_vault.py (python).
resource: /tests/upstream/test_vault.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /tests/upstream/test_vault.py
  title: tests/upstream/test_vault.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: f712315e5373d528ce4db1d209d60405811e965dc7e96080b804af5b8b1f19c2
okf_id: okf_6b3ad728b76726baad0764557f41d3aa
---

# Overview

Auto-generated concept for `tests/upstream/test_vault.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/upstream/test_vault.py` |
| Bytes | 19842 |
| Lines | 489 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_make_bundle` | 32 |
| function | `_write_vault` | 41 |
| function | `_vault_data` | 48 |
| class | `TestLoadVaultNominal` | 61 |
| method | `TestLoadVaultNominal.test_returns_vault_config_type` | 62 |
| method | `TestLoadVaultNominal.test_version_field` | 68 |
| method | `TestLoadVaultNominal.test_name_field` | 74 |
| method | `TestLoadVaultNominal.test_single_bundle_path` | 80 |
| method | `TestLoadVaultNominal.test_single_bundle_manifest` | 87 |
| method | `TestLoadVaultNominal.test_multiple_bundles` | 93 |
| method | `TestLoadVaultNominal.test_bundle_entry_type` | 105 |
| method | `TestLoadVaultNominal.test_explicit_manifest_field` | 111 |
| class | `TestLoadVaultErrors` | 126 |
| method | `TestLoadVaultErrors.test_file_not_found` | 127 |
| method | `TestLoadVaultErrors.test_invalid_json` | 131 |
| method | `TestLoadVaultErrors.test_not_a_json_object` | 137 |
| method | `TestLoadVaultErrors.test_bundles_key_absent` | 143 |
| method | `TestLoadVaultErrors.test_bundles_empty_list` | 148 |
| method | `TestLoadVaultErrors.test_bundle_missing_path_key` | 155 |
| method | `TestLoadVaultErrors.test_bundle_not_a_mapping` | 162 |
| method | `TestLoadVaultErrors.test_bundle_path_not_exists` | 167 |
| method | `TestLoadVaultErrors.test_default_manifest_not_exists` | 174 |
| method | `TestLoadVaultErrors.test_custom_manifest_not_exists` | 182 |
| class | `TestLoadVaultDefaults` | 197 |
| method | `TestLoadVaultDefaults.test_absent_manifest_defaults_to_okf_base_yaml` | 198 |
| method | `TestLoadVaultDefaults.test_name_defaults_to_empty_when_absent` | 204 |
| class | `TestLoadVaultPathResolution` | 219 |
| method | `TestLoadVaultPathResolution.test_absolute_bundle_path_preserved` | 220 |
| method | `TestLoadVaultPathResolution.test_relative_bundle_path_resolved_to_vault_parent` | 227 |
| method | `TestLoadVaultPathResolution.test_manifest_resolved_relative_to_bundle` | 237 |
| class | `TestLoadVaultVersionWarnings` | 254 |
| method | `TestLoadVaultVersionWarnings.test_absent_version_sets_none` | 255 |
| method | `TestLoadVaultVersionWarnings.test_absent_version_prints_warning` | 263 |
| method | `TestLoadVaultVersionWarnings.test_unknown_version_stores_value` | 273 |
| method | `TestLoadVaultVersionWarnings.test_unknown_version_prints_warning` | 284 |
| method | `TestLoadVaultVersionWarnings.test_known_version_no_warning` | 297 |
| class | `TestRunAuditVaultIndex` | 312 |
| method | `TestRunAuditVaultIndex._make_md_bundle` | 313 |
| method | `TestRunAuditVaultIndex.test_vault_index_resolves_wikilink` | 327 |
| method | `TestRunAuditVaultIndex.test_vault_index_skips_index_build` | 337 |
| method | `TestRunAuditVaultIndex.test_none_vault_index_builds_from_vault_paths` | 347 |
| function | `_make_cli_bundle` | 361 |
| class | `TestCmdAuditVault` | 381 |
| method | `TestCmdAuditVault.test_full_vault_exit_0` | 382 |
| method | `TestCmdAuditVault.test_vault_error_exit_2` | 389 |
| method | `TestCmdAuditVault.test_vault_json_with_bundle_exit_0` | 396 |
| method | `TestCmdAuditVault.test_full_vault_with_apply_writes_json` | 405 |
| method | `TestCmdAuditVault.test_apply_twice_creates_v2` | 416 |
| class | `TestCmdValidateVault` | 429 |
| method | `TestCmdValidateVault.test_full_vault_exit_0` | 430 |
| method | `TestCmdValidateVault.test_vault_error_exit_2` | 437 |
| method | `TestCmdValidateVault.test_ambiguous_targets_exit_2` | 444 |
| method | `TestCmdValidateVault.test_explicit_manifest_with_vault` | 453 |
| method | `TestCmdValidateVault.test_explicit_manifest_with_targets_and_vault` | 463 |
| method | `TestCmdValidateVault.test_full_vault_json_output` | 480 |

## Content

Excerpt of `tests/upstream/test_vault.py` (captured at generation).

```python
"""Tests for okfoo.vault — load_vault, VaultConfig, BundleEntry."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
import yaml

from okfoo.audit import run_audit
from okfoo.cli import _cmd_audit, _cmd_validate, build_parser
from okfoo.vault import BundleEntry, VaultConfig, VaultError, load_vault

# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

_MINIMAL_MANIFEST = """\
okf_version: "0.1"
base:
  name: test-bundle
  roots:
    - path: {root}
  reserved_files:
    index: index.md
    log: log.md
"""


def _make_bundle(tmp_path: Path, name: str = "bundle") -> Path:
    """Return a bundle directory containing a minimal okf-base.yaml."""
    bundle = tmp_path / name
    bundle.mkdir()
    manifest_content = _MINIMAL_MANIFEST.format(root=bundle.as_posix())
    (bundle / "okf-base.yaml").write_text(manifest_content, encoding="utf-8")
    return bundle


def _write_vault(tmp_path: Path, data: dict[str, Any]) -> Path:
    """Write a vault JSON file and return its path."""
    vault_file = tmp_path / "okf-vault.json"
    vault_file.write_text(json.dumps(data), encoding="utf-8")
    return vault_file


def _vault_data(bundles: list[dict[str, Any]], **extra: Any) -> dict[str, Any]:
    """Build minimal vault JSON data with the given bundles."""
    base: dict[str, Any] = {"okf_vault_version": "0.1", "name": "test-vault"}
    base.update(extra)
    base["bundles"] = bundles
    return base


# ---------------------------------------------------------------------------
# Nominal / happy-path tests
# ---------------------------------------------------------------------------


class TestLoadVaultNominal:
    def test_returns_vault_config_type(self, tmp_path: Path) -> None:
        bundle = _make_bundle(tmp_path)
        vault_file = _write_vault(tmp_path, _vault_data([{"path": str(bundle)}]))
        cfg = load_vault(vault_file)
        assert isinstance(cfg, VaultConfig)

    def test_version_field(self, tmp_path: Path) -> None:
        bundle = _make_bundle(tmp_path)
        vault_file = _write_vault(tmp_path, _vault_data([{"path": str(bundle)}]))
        cfg = load_vault(vault_file)
        assert cfg.okf_vault_version == "0.1"

    def test_name_field(self, tmp_path: Path) -> None:
        bundle = _make_bundle(tmp_path)
        vault_file = _write_vault(tmp_path, _vault_data([{"path": str(bundle)}]))
        cfg = load_vault(vault_file)
        assert cfg.name == "test-vault"

    def test_single_bundle_path(self, tmp_path: Path) -> None:
        bundle = _make_bundle(tmp_path)
        vault_file = _write_vault(tmp_path, _vault_data([{"path": str(bundle)}]))
        cfg = load_vault(vault_file)
        assert len(cfg.bundles) == 1
        assert cfg.bundles[0].path == bundle

    def test_single_bundle_manifest(self, tmp_path: Path) -> None:
        bundle = _make_bundle(tmp_path)
        vault_file = _write_vault(tmp_path, _vault_data([{"path": str(bundle)}]))
        cfg = load_vault(vault_file)
        assert cfg.bundles[0].manifest_path == bundle / "okf-base.yaml"

    def test_multiple_bundles(self, tmp_path: Path) -> None:
        b1 = _make_bundle(tmp_path, "b1")
        b2 = _make_bundle(tmp_path, "b2")
        vault_file = _write_vault(
            tmp_path,
            _vault_data([{"path": str(b1)}, {"path": str(b2)}]),
        )
        cfg = load_vault(vault_file)
        assert len(cfg.bundles) == 2
        assert cfg.bundles[0].path == b1
        assert cfg.bundles[1].path == b2

    def test_bundle_entry_type(self, tmp_path: Path) -> None:
        bundle = _make_bundle(tmp_path)
        vault_file = _write_vault(tmp_path, _vault_data([{"path": str(bundle)}]))
        cfg = load_vault(vault_file)
        assert isinstance(cfg.bundles[0], BundleEntry)

    def test_explicit_manifest_field(self, tmp_path: Path) -> None:
        bundle = _make_bundle(tmp_path)
        vault_file = _write_vault(
            tmp_path,
            _vault_data([{"path": str(bundle), "manifest": "okf-base.yaml"}]),
        )
        cfg = load_vault(vault_file)
        assert cfg.bundles[0].manifest_path == bundle / "okf-base.yaml"
```
