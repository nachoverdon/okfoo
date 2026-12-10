---
type: Source
title: test_validate.py
description: Source file tests/upstream/test_validate.py (python).
resource: /tests/upstream/test_validate.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /tests/upstream/test_validate.py
  title: tests/upstream/test_validate.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: e8a1f08a1ee294c809167af7e19833cced1cd34b9e38d384d2f26552ab7c919a
okf_id: okf_ff4fcdab09f5addb992c18396b2718f8
---

# Overview

Auto-generated concept for `tests/upstream/test_validate.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/upstream/test_validate.py` |
| Bytes | 82113 |
| Lines | 2337 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_codes` | 32 |
| class | `TestF001` | 41 |
| method | `TestF001.test_triggers_on_no_frontmatter` | 42 |
| method | `TestF001.test_passes_with_frontmatter` | 46 |
| method | `TestF001.test_f001_blocks_f002` | 50 |
| class | `TestF002` | 60 |
| method | `TestF002.test_triggers_on_missing_type` | 61 |
| method | `TestF002.test_triggers_on_empty_type` | 65 |
| method | `TestF002.test_passes_with_type_present` | 69 |
| class | `TestF003` | 79 |
| method | `TestF003.test_triggers_on_generated_without_by` | 80 |
| method | `TestF003.test_triggers_on_generated_not_a_mapping` | 87 |
| method | `TestF003.test_passes_with_generated_by_present` | 93 |
| method | `TestF003.test_absent_generated_produces_nothing` | 99 |
| method | `TestF003.test_does_not_fire_on_okf_version_01` | 103 |
| class | `TestF004` | 117 |
| method | `TestF004.test_triggers_on_entry_without_resource` | 118 |
| method | `TestF004.test_triggers_on_non_list_shape` | 124 |
| method | `TestF004.test_triggers_on_entry_not_a_mapping` | 130 |
| method | `TestF004.test_passes_with_resource_present` | 136 |
| method | `TestF004.test_absent_sources_produces_nothing` | 143 |
| method | `TestF004.test_does_not_fire_on_okf_version_01` | 147 |
| class | `TestF005` | 161 |
| method | `TestF005.test_triggers_on_missing_runtime` | 162 |
| method | `TestF005.test_passes_with_runtime_present` | 166 |
| method | `TestF005.test_absent_type_produces_nothing` | 172 |
| method | `TestF005.test_does_not_fire_on_okf_version_01` | 176 |
| class | `TestR001` | 188 |
| method | `TestR001.test_triggers_on_non_root_index_with_frontmatter` | 189 |
| method | `TestR001.test_triggers_on_root_index_with_extra_keys` | 194 |
| method | `TestR001.test_passes_on_index_without_frontmatter` | 199 |
| method | `TestR001.test_passes_on_root_index_with_only_okf_version` | 204 |
| class | `TestR002` | 215 |
| method | `TestR002.test_triggers_on_non_iso_date_heading` | 216 |
| method | `TestR002.test_passes_on_iso_date_heading` | 221 |
| method | `TestR002.test_passes_on_log_without_h2` | 226 |
| class | `TestF101` | 237 |
| method | `TestF101.test_triggers_on_unknown_type` | 238 |
| method | `TestF101.test_passes_on_known_type` | 247 |
| class | `TestF102` | 264 |
| method | `TestF102.test_triggers_on_missing_required_field` | 265 |
| method | `TestF102.test_passes_with_all_required_fields` | 279 |
| class | `TestF105` | 298 |
| method | `TestF105.test_triggers_on_invalid_value` | 299 |
| method | `TestF105.test_passes_on_valid_value` | 316 |
| method | `TestF105.test_applies_to_optional_property` | 327 |
| method | `TestF105.test_impact_values_checked_on_task_type` | 352 |
| method | `TestF105.test_absent_optional_property_does_not_trigger` | 383 |
| method | `TestF105.test_triggers_on_invalid_element_in_list_value` | 403 |
| class | `TestF106` | 431 |
| method | `TestF106.test_triggers_on_alias_type` | 432 |
| method | `TestF106.test_passes_on_canonical_type` | 444 |
| class | `TestS102` | 463 |
| method | `TestS102.test_triggers_on_non_iso_date` | 464 |
| method | `TestS102.test_passes_on_iso_date` | 481 |
| method | `TestS102.test_s102_checked_even_when_type_undeclared` | 492 |
| method | `TestS102.test_s102_impossible_date_rejected` | 503 |
| class | `TestL001` | 524 |
| method | `TestL001.test_triggers_on_broken_wikilink` | 525 |
| method | `TestL001.test_passes_when_target_in_external_refs` | 530 |
| method | `TestL001.test_off_level_returns_empty` | 535 |
| method | `TestL001.test_error_level_sets_severity` | 540 |
| class | `TestL002` | 551 |
| method | `TestL002.test_triggers_on_broken_md_link` | 552 |
| method | `TestL002.test_passes_on_working_md_link` | 557 |
| method | `TestL002.test_external_broken_not_flagged` | 562 |
| class | `TestL003` | 573 |
| method | `TestL003.test_triggers_on_ambiguous_wikilink` | 574 |
| method | `TestL003.test_passes_on_unambiguous_wikilink` | 579 |
| class | `TestS202` | 629 |
| method | `TestS202.test_triggers_on_multiple_cohesion_clusters` | 630 |
| method | `TestS202.test_passes_on_single_cluster` | 644 |
| method | `TestS202.test_off_level_returns_empty` | 658 |
| method | `TestS202.test_min_lines_gate_suppresses_short_files` | 672 |
| method | `TestS202.test_exempt_type_suppresses_check` | 689 |
| method | `TestS202.test_exempt_path_suppresses_check` | 706 |
| method | `TestS202.test_error_level_sets_severity` | 723 |
| method | `TestS202.test_manifest_tau_is_honoured_not_hardcoded` | 737 |
| class | `TestR201` | 776 |
| method | `TestR201.test_triggers_on_missing_reserved_files` | 777 |
| method | `TestR201.test_passes_when_reserved_files_present` | 786 |
| method | `TestR201.test_off_level_returns_empty` | 796 |
| class | `TestF201` | 810 |
| method | `TestF201.test_triggers_on_unknown_field` | 811 |
| method | `TestF201.test_passes_on_known_fields_only` | 831 |
| method | `TestF201.test_off_level_returns_empty` | 846 |
| class | `TestS203` | 870 |
| method | `TestS203.test_triggers_on_unknown_status` | 871 |
| method | `TestS203.test_passes_on_known_status` | 877 |
| method | `TestS203.test_neutralised_by_profile_status_values` | 883 |
| class | `TestS204` | 905 |
| method | `TestS204.test_triggers_on_malformed_stale_after` | 906 |
| method | `TestS204.test_passes_on_wellformed_stale_after` | 912 |
| method | `TestS204.test_skipped_when_already_covered_by_s102` | 918 |
| method | `TestS204.test_s204_datetime_with_offset_accepted` | 928 |
| method | `TestS204.test_s204_naive_datetime_rejected` | 935 |
| method | `TestS204.test_s204_bare_date_reported_as_legacy` | 944 |
| method | `TestS204.test_s204_bare_date_declared_in_date_fields_not_legacy` | 953 |
| method | `TestS204.test_s204_sources_last_modified_checked` | 964 |
| method | `TestS204.test_s204_usage_window_checked` | 976 |
| class | `TestS205` | 989 |
| method | `TestS205.test_triggers_on_generated_at_date_only` | 990 |
| method | `TestS205.test_passes_on_generated_at_iso_datetime` | 1002 |
| method | `TestS205.test_s205_naive_datetime_rejected` | 1014 |
| method | `TestS205.test_passes_on_generated_at_space_separator_with_offset` | 1026 |
| method | `TestS205.test_triggers_on_verified_at_date_only` | 1038 |
| class | `TestS206` | 1056 |
| method | `TestS206.test_triggers_on_malformed_generated_by` | 1057 |
| method | `TestS206.test_passes_on_producer_version_form` | 1063 |
| method | `TestS206.test_passes_on_human_form` | 1075 |
| method | `TestS206.test_triggers_on_malformed_verified_by` | 1084 |
| class | `TestVerifiedShorthand` | 1099 |
| method | `TestVerifiedShorthand.test_bare_mapping_not_flagged_for_its_shape` | 1100 |
| method | `TestVerifiedShorthand.test_bare_mapping_contents_still_checked` | 1112 |
| class | `TestS210` | 1127 |
| method | `TestS210.test_triggers_on_verified_json_string` | 1128 |
| method | `TestS210.test_triggers_on_generated_string` | 1141 |
| method | `TestS210.test_triggers_on_verified_list_of_strings` | 1147 |
| method | `TestS210.test_passes_on_mapping_and_list_of_mappings` | 1153 |
| method | `TestS210.test_absent_optional_families_do_not_trigger` | 1166 |
| method | `TestS210.test_silent_when_level_off` | 1170 |
| class | `TestS207` | 1182 |
| method | `TestS207.test_triggers_on_malformed_parameters` | 1183 |
| method | `TestS207.test_passes_on_wellformed_parameters` | 1197 |
| method | `TestS207.test_triggers_on_executor_missing_receipt` | 1211 |
| method | `TestS207.test_triggers_on_attester_missing_resource` | 1225 |
| method | `TestS207.test_triggers_on_computation_field_and_block_both_present` | 1239 |
| method | `TestS207.test_triggers_on_computation_field_and_block_both_absent` | 1252 |
| method | `TestS207.test_passes_on_computation_block_only` | 1261 |
| class | `TestOkfV02ShapesFamily` | 1276 |
| method | `TestOkfV02ShapesFamily.test_off_level_returns_empty` | 1277 |
| method | `TestOkfV02ShapesFamily.test_clean_concept_produces_nothing` | 1283 |
| method | `TestOkfV02ShapesFamily.test_no_regression_on_okf_v01` | 1289 |
| class | `TestS208` | 1310 |
| method | `TestS208.test_triggers_on_timestamp_not_declared_in_profile` | 1311 |
| method | `TestS208.test_neutralised_when_timestamp_declared_in_profile` | 1321 |
| method | `TestS208.test_silent_on_declared_okf_v01` | 1338 |
| method | `TestS208.test_silent_with_no_manifest_declared_version` | 1348 |
| method | `TestS208.test_triggers_on_citations_heading` | 1358 |
| method | `TestS208.test_passes_without_citations_heading` | 1368 |
| method | `TestS208.test_citations_never_neutralised_by_profile` | 1378 |
| method | `TestS208.test_off_level_returns_empty` | 1392 |
| class | `TestS209` | 1408 |
| method | `TestS209.test_triggers_when_evaluation_date_reaches_stale_after` | 1409 |
| method | `TestS209.test_triggers_when_evaluation_date_passes_stale_after` | 1418 |
| method | `TestS209.test_passes_when_evaluation_date_precedes_stale_after` | 1427 |
| method | `TestS209.test_evaluation_date_appears_in_message` | 1436 |
| method | `TestS209.test_silent_when_stale_after_absent` | 1445 |
| method | `TestS209.test_s209_past_datetime_stale` | 1454 |
| method | `TestS209.test_s209_future_datetime_not_stale` | 1463 |
| method | `TestS209.test_silent_when_stale_after_naive_datetime` | 1472 |
| method | `TestS209.test_silent_when_stale_after_malformed` | 1481 |
| method | `TestS209.test_off_level_returns_empty` | 1490 |
| method | `TestS209.test_no_regression_on_resolved_okf_v01` | 1499 |
| class | `TestValidateFile` | 1515 |
| method | `TestValidateFile.test_conforming_file_returns_no_errors` | 1516 |
| method | `TestValidateFile.test_f001_on_no_frontmatter` | 1531 |
| method | `TestValidateFile.test_utf8_bom_file_does_not_trigger_f001` | 1543 |
| method | `TestValidateFile.test_non_utf8_file_returns_f001_without_crash` | 1555 |
| method | `TestValidateFile.test_run_validate_continues_after_non_utf8_file` | 1568 |
| method | `TestValidateFile.test_s202_fires_end_to_end_via_manifest_split_block` | 1583 |
| method | `TestValidateFile.test_absolute_link_resolves_across_multi_root_base` | 1628 |
| method | `TestValidateFile.test_absolute_link_missing_from_all_roots_still_flagged` | 1665 |
| class | `TestAttestedComputationExemptionMatrix` | 1710 |
| method | `TestAttestedComputationExemptionMatrix.test_undeclared_type_gets_f101_and_f005_together` | 1711 |
| method | `TestAttestedComputationExemptionMatrix.test_declared_type_gets_normal_profile_stacking_no_exemption_needed` | 1746 |
| class | `TestRunValidate` | 1788 |
| method | `TestRunValidate.test_conforming_dir_returns_exit_0` | 1789 |
| method | `TestRunValidate.test_nonconforming_dir_returns_exit_1` | 1803 |
| method | `TestRunValidate.test_invalid_manifest_raises_manifest_error` | 1813 |
| method | `TestRunValidate.test_warnings_only_returns_exit_0` | 1821 |
| method | `TestRunValidate.test_relative_dir_target_does_not_raise` | 1836 |
| method | `TestRunValidate.test_relative_single_file_target_does_not_raise` | 1856 |
| method | `TestRunValidate.test_absolute_single_file_target_unchanged` | 1872 |
| method | `TestRunValidate.test_multiroot_relative_target_matches_correct_root` | 1886 |
| function | `_versioned_manifest` | 1927 |
| function | `_validate_one` | 1945 |
| class | `TestOkfAtLeast` | 1957 |
| method | `TestOkfAtLeast.test_compares_versions_numerically` | 1969 |
| class | `TestR001OkfV03` | 1987 |
| method | `TestR001OkfV03.test_root_index_bundle_metadata_passes_on_03` | 1988 |
| method | `TestR001OkfV03.test_root_index_bundle_metadata_fails_on_02` | 1994 |
| method | `TestR001OkfV03.test_subfolder_index_with_frontmatter_fails_on_03` | 2000 |
| method | `TestR001OkfV03.test_subfolder_index_with_unparsable_frontmatter_fails_on_03` | 2007 |
| method | `TestR001OkfV03.test_root_index_with_unparsable_frontmatter_fails_on_03` | 2014 |
| method | `TestR001OkfV03.test_index_without_frontmatter_passes_on_03` | 2021 |
| method | `TestR001OkfV03.test_validate_file_uses_manifest_version` | 2027 |
| class | `TestR002OkfV03` | 2032 |
| method | `TestR002OkfV03.test_log_with_frontmatter_fails_on_03` | 2033 |
| method | `TestR002OkfV03.test_log_with_frontmatter_unchanged_on_02` | 2038 |
| method | `TestR002OkfV03.test_log_without_frontmatter_passes_on_03` | 2043 |
| class | `TestCoreRulesOkfV03` | 2048 |
| method | `TestCoreRulesOkfV03.test_f003_fires_on_03` | 2049 |
| method | `TestCoreRulesOkfV03.test_f004_fires_on_03` | 2055 |
| method | `TestCoreRulesOkfV03.test_f005_fires_on_03` | 2061 |
| class | `TestShapesFamilyOkfV03` | 2079 |
| method | `TestShapesFamilyOkfV03.test_rule_fires_on_02_and_03` | 2082 |
| method | `TestShapesFamilyOkfV03.test_s209_fires_on_02_and_03` | 2089 |
| method | `TestShapesFamilyOkfV03.test_s209_bare_date_is_start_of_day_utc_on_03` | 2099 |
| method | `TestShapesFamilyOkfV03.test_s204_accepts_bare_date_on_03` | 2118 |

## API Documentation

````text
[module] test_validate

OKF validation tests — 15 rules (F001, F002, R001, R002,
F101, F102, F105, F106, S102, L001-L003, S202, R201, F201).

[method] TestS202.test_manifest_tau_is_honoured_not_hardcoded

A custom low split_config.tau must suppress a clustering that
fires at the 0.15 default, proving check_hygiene_structure passes
split_config.tau through to analyze_cohesion rather than a
module-level constant.

[method] TestValidateFile.test_s202_fires_end_to_end_via_manifest_split_block

Regression guard for the analyze_cohesion wiring: exercises
load_manifest -> validate_file -> check_hygiene_structure ->
analyze_cohesion end-to-end, driven by a manifest that declares
the hygiene.split block, not cohesion.py in isolation.

[method] TestValidateFile.test_absolute_link_resolves_across_multi_root_base

Regression guard for L002 on multi-root bases: an absolute link
owned by root A must resolve against root B too, mirroring how
wikilinks already resolve at base scale via base_index.

[method] TestRunValidate.test_relative_dir_target_does_not_raise

Regression guard: a CLI-style relative target (e.g. `okfoo
validate --manifest m.yaml docs/` run from the repo root) must not
raise ValueError when compared against the manifest's resolved
(absolute) roots.

[method] TestRunValidate.test_multiroot_relative_target_matches_correct_root

A relative target under the second declared root must resolve to
that root (and its exclude_patterns), not silently fall back to the
first root.
````

## Content

Excerpt of `tests/upstream/test_validate.py` (captured at generation).

```python
"""OKF validation tests — 15 rules (F001, F002, R001, R002,
F101, F102, F105, F106, S102, L001-L003, S202, R201, F201)."""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, date, datetime
from pathlib import Path

import pytest

from okfoo.manifest import SplitConfig, TypeConfig, load_manifest, okf_at_least
from okfoo.scanner import MarkdownLink, WikiLink, build_file_index
from okfoo.validate import (
    Diagnostic,
    check_core_concept,
    check_core_reserved_index,
    check_core_reserved_log,
    check_hygiene_legacy_forms,
    check_hygiene_links,
    check_hygiene_okf_v02_shapes,
    check_hygiene_reserved,
    check_hygiene_stale_content,
    check_hygiene_structure,
    check_hygiene_unknown_fields,
    check_profile,
    run_validate,
    validate_file,
)


def _codes(diags: list[Diagnostic]) -> list[str]:
    return [d.code for d in diags]


# ---------------------------------------------------------------------------
# F001 — frontmatter absent
# ---------------------------------------------------------------------------


class TestF001:
    def test_triggers_on_no_frontmatter(self) -> None:
        diags = check_core_concept("test.md", None)
        assert "F001" in _codes(diags)

    def test_passes_with_frontmatter(self) -> None:
        diags = check_core_concept("test.md", {"type": "Reference"})
        assert "F001" not in _codes(diags)

    def test_f001_blocks_f002(self) -> None:
        diags = check_core_concept("test.md", None)
        assert "F002" not in _codes(diags)


# ---------------------------------------------------------------------------
# F002 — type field absent
# ---------------------------------------------------------------------------


class TestF002:
    def test_triggers_on_missing_type(self) -> None:
        diags = check_core_concept("test.md", {"title": "No type"})
        assert "F002" in _codes(diags)

    def test_triggers_on_empty_type(self) -> None:
        diags = check_core_concept("test.md", {"type": ""})
        assert "F002" in _codes(diags)

    def test_passes_with_type_present(self) -> None:
        diags = check_core_concept("test.md", {"type": "Reference"})
        assert not diags


# ---------------------------------------------------------------------------
# F003 — `generated` present without `generated.by`
# ---------------------------------------------------------------------------


class TestF003:
    def test_triggers_on_generated_without_by(self) -> None:
        diags = check_core_concept(
            "test.md",
            {"type": "Reference", "generated": {"at": "2026-01-01T00:00:00Z"}},
        )
        assert "F003" in _codes(diags)

    def test_triggers_on_generated_not_a_mapping(self) -> None:
        diags = check_core_concept(
            "test.md", {"type": "Reference", "generated": "reference_agent/1.0"}
        )
        assert "F003" in _codes(diags)

    def test_passes_with_generated_by_present(self) -> None:
        diags = check_core_concept(
            "test.md", {"type": "Reference", "generated": {"by": "human:mdaviaud"}}
        )
        assert "F003" not in _codes(diags)

    def test_absent_generated_produces_nothing(self) -> None:
        diags = check_core_concept("test.md", {"type": "Reference"})
        assert "F003" not in _codes(diags)

    def test_does_not_fire_on_okf_version_01(self) -> None:
        diags = check_core_concept(
            "test.md",
            {"type": "Reference", "generated": {"at": "2026-01-01T00:00:00Z"}},
            okf_version="0.1",
        )
        assert "F003" not in _codes(diags)


# ---------------------------------------------------------------------------
# F004 — `sources` entry without `resource`
# ---------------------------------------------------------------------------


class TestF004:
    def test_triggers_on_entry_without_resource(self) -> None:
        diags = check_core_concept(
            "test.md", {"type": "Reference", "sources": [{"id": "s1"}]}
        )
        assert "F004" in _codes(diags)

    def test_triggers_on_non_list_shape(self) -> None:
        diags = check_core_concept(
            "test.md", {"type": "Reference", "sources": "not-a-list"}
        )
        assert "F004" in _codes(diags)

    def test_triggers_on_entry_not_a_mapping(self) -> None:
        diags = check_core_concept(
            "test.md", {"type": "Reference", "sources": ["not-a-mapping"]}
        )
        assert "F004" in _codes(diags)

    def test_passes_with_resource_present(self) -> None:
        diags = check_core_concept(
            "test.md",
            {"type": "Reference", "sources": [{"id": "s1", "resource": "/a.md"}]},
        )
        assert "F004" not in _codes(diags)

    def test_absent_sources_produces_nothing(self) -> None:
        diags = check_core_concept("test.md", {"type": "Reference"})
        assert "F004" not in _codes(diags)

    def test_does_not_fire_on_okf_version_01(self) -> None:
        diags = check_core_concept(
            "test.md",
            {"type": "Reference", "sources": [{"id": "s1"}]},
            okf_version="0.1",
        )
        assert "F004" not in _codes(diags)


# ---------------------------------------------------------------------------
# F005 — `Attested Computation` concept without `runtime`
# ---------------------------------------------------------------------------


class TestF005:
    def test_triggers_on_missing_runtime(self) -> None:
        diags = check_core_concept("test.md", {"type": "Attested Computation"})
        assert "F005" in _codes(diags)

    def test_passes_with_runtime_present(self) -> None:
        diags = check_core_concept(
            "test.md", {"type": "Attested Computation", "runtime": "dbt/1.8"}
        )
        assert "F005" not in _codes(diags)

    def test_absent_type_produces_nothing(self) -> None:
        diags = check_core_concept("test.md", {"type": "Reference"})
        assert "F005" not in _codes(diags)

    def test_does_not_fire_on_okf_version_01(self) -> None:
        diags = check_core_concept(
            "test.md", {"type": "Attested Computation"}, okf_version="0.1"
        )
        assert "F005" not in _codes(diags)


# ---------------------------------------------------------------------------
# R001 — frontmatter forbidden in index.md
# ---------------------------------------------------------------------------


class TestR001:
    def test_triggers_on_non_root_index_with_frontmatter(self) -> None:
        content = "---\ntype: Reference\n---\n# Index\n"
        diags = check_core_reserved_index("sub/index.md", content, is_root_index=False)
        assert "R001" in _codes(diags)

    def test_triggers_on_root_index_with_extra_keys(self) -> None:
        content = "---\nokf_version: '0.1'\ntype: Reference\n---\n"
        diags = check_core_reserved_index("index.md", content, is_root_index=True)
        assert "R001" in _codes(diags)

    def test_passes_on_index_without_frontmatter(self) -> None:
        content = "# Index\nNo frontmatter here\n"
        diags = check_core_reserved_index("index.md", content, is_root_index=False)
        assert not diags

    def test_passes_on_root_index_with_only_okf_version(self) -> None:
        content = "---\nokf_version: '0.1'\n---\n# Root Index\n"
        diags = check_core_reserved_index("index.md", content, is_root_index=True)
        assert not diags


# ---------------------------------------------------------------------------
# R002 — non-ISO date heading in log.md
# ---------------------------------------------------------------------------


class TestR002:
    def test_triggers_on_non_iso_date_heading(self) -> None:
        content = "## 22 May 2026\n\nSome content\n"
        diags = check_core_reserved_log("log.md", content)
        assert "R002" in _codes(diags)

    def test_passes_on_iso_date_heading(self) -> None:
        content = "## 2026-05-22\n\nSome content\n"
        diags = check_core_reserved_log("log.md", content)
        assert not diags

    def test_passes_on_log_without_h2(self) -> None:
        content = "# Journal\n\nSome content\n"
        diags = check_core_reserved_log("log.md", content)
        assert not diags


# ---------------------------------------------------------------------------
# F101 — type not in declared types
# ---------------------------------------------------------------------------


class TestF101:
    def test_triggers_on_unknown_type(
        self, profile_manifest: tuple[Path, Path]
    ) -> None:
        manifest_path, _ = profile_manifest
        m = load_manifest(manifest_path)
        assert m.profile is not None
        diags = check_profile("doc.md", {"type": "Unknown"}, m.profile)
        assert "F101" in _codes(diags)

    def test_passes_on_known_type(self, profile_manifest: tuple[Path, Path]) -> None:
        manifest_path, _ = profile_manifest
        m = load_manifest(manifest_path)
        assert m.profile is not None
        diags = check_profile(
            "doc.md",
            {"type": "JournalEntry", "created": "2026-01-01"},
            m.profile,
        )
        assert "F101" not in _codes(diags)


# ---------------------------------------------------------------------------
# F102 — missing required field
# ---------------------------------------------------------------------------


class TestF102:
    def test_triggers_on_missing_required_field(
        self, profile_manifest: tuple[Path, Path]
    ) -> None:
        manifest_path, _ = profile_manifest
        m = load_manifest(manifest_path)
        assert m.profile is not None
        # Decision requires type, statut, created — omit created
        diags = check_profile(
            "doc.md",
            {"type": "Decision", "statut": "Accepté"},
            m.profile,
        )
        assert "F102" in _codes(diags)

    def test_passes_with_all_required_fields(
        self, profile_manifest: tuple[Path, Path]
    ) -> None:
        manifest_path, _ = profile_manifest
        m = load_manifest(manifest_path)
        assert m.profile is not None
        diags = check_profile(
            "doc.md",
            {"type": "Decision", "statut": "Accepté", "created": "2026-01-01"},
            m.profile,
        )
        assert "F102" not in _codes(diags)


# ---------------------------------------------------------------------------
# F105 — value outside controlled vocabulary
# ---------------------------------------------------------------------------


class TestF105:
    def test_triggers_on_invalid_value(
        self, profile_manifest: tuple[Path, Path]
    ) -> None:
        manifest_path, _ = profile_manifest
        m = load_manifest(manifest_path)
        assert m.profile is not None
        diags = check_profile(
            "doc.md",
            {
                "type": "Decision",
                "statut": "InProgress",  # not in [Accepté, Proposé, Déprécié]
                "created": "2026-01-01",
            },
            m.profile,
        )
        assert "F105" in _codes(diags)

    def test_passes_on_valid_value(self, profile_manifest: tuple[Path, Path]) -> None:
        manifest_path, _ = profile_manifest
        m = load_manifest(manifest_path)
        assert m.profile is not None
        diags = check_profile(
            "doc.md",
            {"type": "Decision", "statut": "Accepté", "created": "2026-01-01"},
            m.profile,
        )
        assert "F105" not in _codes(diags)

    def test_applies_to_optional_property(self, tmp_path: Path) -> None:
        # The controlled-vocabulary mechanism is orthogonal to required/optional:
        # an *optional* property carrying a `<prop>_values` declaration is still
        # checked when present.
        root = tmp_path / "root"
        root.mkdir()
        f = tmp_path / "m.yaml"
        f.write_text(
            f"base:\n  roots:\n    - path: '{root.as_posix()}'\n"
            "  reserved_files:\n    index: index.md\n    log: log.md\n"
            "profile:\n  types:\n    Note:\n"
            "      required: [type]\n"
            "      optional: [priority]\n"
            "      priority_values: [low, medium, high]\n"
            "      aliases: []\n"
            "  date_fields: []\n",
            encoding="utf-8",
        )
        m = load_manifest(f)
        assert m.profile is not None
        diags = check_profile(
            "doc.md", {"type": "Note", "priority": "urgent"}, m.profile
        )
        assert "F105" in _codes(diags)

    def test_impact_values_checked_on_task_type(self, tmp_path: Path) -> None:
        # AA-005: `impact` is a controlled vocabulary on the `Task` type.
        root = tmp_path / "root"
        root.mkdir()
        f = tmp_path / "m.yaml"
        f.write_text(
            f"base:\n  roots:\n    - path: '{root.as_posix()}'\n"
            "  reserved_files:\n    index: index.md\n    log: log.md\n"
            "profile:\n  types:\n    Task:\n"
            "      required: [created]\n"
            "      optional: [impact]\n"
            "      impact_values: [lecture, reversible, prod, destructif]\n"
            "      aliases: []\n"
            "  date_fields: []\n",
            encoding="utf-8",
        )
        m = load_manifest(f)
        assert m.profile is not None
        bad = check_profile(
            "doc.md",
            {"type": "Task", "created": "2026-10-03", "impact": "inconnu"},
            m.profile,
        )
        good = check_profile(
            "doc.md",
            {"type": "Task", "created": "2026-10-03", "impact": "prod"},
            m.profile,
        )
        assert "F105" in _codes(bad)
        assert "F105" not in _codes(good)

    def test_absent_optional_property_does_not_trigger(self, tmp_path: Path) -> None:
        root = tmp_path / "root"
        root.mkdir()
        f = tmp_path / "m.yaml"
        f.write_text(
            f"base:\n  roots:\n    - path: '{root.as_posix()}'\n"
            "  reserved_files:\n    index: index.md\n    log: log.md\n"
            "profile:\n  types:\n    Note:\n"
            "      required: [type]\n"
            "      optional: [priority]\n"
            "      priority_values: [low, medium, high]\n"
            "      aliases: []\n"
            "  date_fields: []\n",
            encoding="utf-8",
        )
        m = load_manifest(f)
        assert m.profile is not None
        diags = check_profile("doc.md", {"type": "Note"}, m.profile)
        assert "F105" not in _codes(diags)

    def test_triggers_on_invalid_element_in_list_value(self, tmp_path: Path) -> None:
        root = tmp_path / "root"
        root.mkdir()
        f = tmp_path / "m.yaml"
        f.write_text(
            f"base:\n  roots:\n    - path: '{root.as_posix()}'\n"
            "  reserved_files:\n    index: index.md\n    log: log.md\n"
            "profile:\n  types:\n    Note:\n"
            "      required: [type]\n"
            "      optional: [tags]\n"
            "      tags_values: [python, rust]\n"
            "      aliases: []\n"
            "  date_fields: []\n",
            encoding="utf-8",
        )
        m = load_manifest(f)
        assert m.profile is not None
        diags = check_profile(
            "doc.md", {"type": "Note", "tags": ["python", "cobol"]}, m.profile
        )
        assert "F105" in _codes(diags)


# ---------------------------------------------------------------------------
# F106 — non-normalised type spelling (alias)
# ---------------------------------------------------------------------------


class TestF106:
    def test_triggers_on_alias_type(self, profile_manifest: tuple[Path, Path]) -> None:
        manifest_path, _ = profile_manifest
        m = load_manifest(manifest_path)
        assert m.profile is not None
        # "adr" is an alias of "Decision"
        diags = check_profile(
            "doc.md",
            {"type": "adr", "statut": "Accepté", "created": "2026-01-01"},
            m.profile,
        )
        assert "F106" in _codes(diags)

    def test_passes_on_canonical_type(
        self, profile_manifest: tuple[Path, Path]
    ) -> None:
        manifest_path, _ = profile_manifest
        m = load_manifest(manifest_path)
        assert m.profile is not None
        diags = check_profile(
            "doc.md",
            {"type": "Decision", "statut": "Accepté", "created": "2026-01-01"},
            m.profile,
        )
        assert "F106" not in _codes(diags)


# ---------------------------------------------------------------------------
# S102 — incorrectly formatted date
# ---------------------------------------------------------------------------


class TestS102:
    def test_triggers_on_non_iso_date(
        self, profile_manifest: tuple[Path, Path]
    ) -> None:
        manifest_path, _ = profile_manifest
        m = load_manifest(manifest_path)
        assert m.profile is not None
        diags = check_profile(
            "doc.md",
            {
                "type": "Decision",
                "statut": "Accepté",
                "created": "01/01/2026",
            },
            m.profile,
        )
        assert "S102" in _codes(diags)

    def test_passes_on_iso_date(self, profile_manifest: tuple[Path, Path]) -> None:
        manifest_path, _ = profile_manifest
        m = load_manifest(manifest_path)
        assert m.profile is not None
        diags = check_profile(
            "doc.md",
            {"type": "Decision", "statut": "Accepté", "created": "2026-01-01"},
            m.profile,
        )
        assert "S102" not in _codes(diags)

    def test_s102_checked_even_when_type_undeclared(
        self, profile_manifest: tuple[Path, Path]
    ) -> None:
        manifest_path, _ = profile_manifest
        m = load_manifest(manifest_path)
        assert m.profile is not None
        diags = check_profile(
            "doc.md", {"type": "Undeclared", "created": "2026-02-30"}, m.profile
        )
```
