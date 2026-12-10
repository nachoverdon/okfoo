---
type: Source
title: validate.py
description: Source file src/okfoo/validate.py (python).
resource: /src/okfoo/validate.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:34:08+00:00'
sources:
- id: source
  resource: /src/okfoo/validate.py
  title: src/okfoo/validate.py
  last_modified: '2026-12-09T22:34:08+00:00'
x-okfoo-source-hash: dcc22de35b45f7ce8db36ea05bc666cfcbaa60232c550f9707f9afb3eed460bf
okf_id: okf_cc4cf70de7ca785f4674cb85428a88d5
---

# Overview

Auto-generated concept for `src/okfoo/validate.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/validate.py` |
| Bytes | 56558 |
| Lines | 1697 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_is_calendar_date` | 45 |
| function | `_classify_timestamp` | 69 |
| function | `_to_utc_instant` | 92 |
| class | `Diagnostic` | 145 |
| function | `undecodable_diagnostic` | 161 |
| function | `_has_type` | 179 |
| function | `check_core_concept` | 193 |
| function | `check_core_reserved_index` | 359 |
| function | `check_core_reserved_log` | 432 |
| function | `dispatch_reserved_file` | 481 |
| function | `_resolve_type` | 536 |
| function | `_check_date_fields` | 570 |
| function | `check_profile` | 619 |
| function | `check_hygiene_unknown_fields` | 712 |
| function | `_verified_entries` | 748 |
| function | `_timestamp_keys` | 768 |
| function | `_check_s207_attested_computation` | 793 |
| function | `check_hygiene_okf_v02_shapes` | 905 |
| function | `check_hygiene_legacy_forms` | 1094 |
| function | `check_hygiene_stale_content` | 1186 |
| function | `check_hygiene_links` | 1256 |
| function | `_net_content_lines` | 1318 |
| function | `check_hygiene_structure` | 1332 |
| function | `check_hygiene_reserved` | 1393 |
| function | `validate_file` | 1436 |
| function | `run_validate` | 1603 |

## API Documentation

````text
[module] validate

Normative validation of OKF Markdown files — exit 0 if conformant, 1 otherwise.

[function] _is_calendar_date

Return True if a YYYY-MM-DD string is a real calendar day.

Args:
    val: String already matching ``_ISO_DATE_RE``.

Returns:
    False for impossible dates such as ``2026-02-30``.

[function] _classify_timestamp

Classify a frontmatter timestamp value as written.

Args:
    val: Timestamp string.

Returns:
    ``"datetime"`` for an ISO 8601 date-time with an explicit offset,
    ``"naive"`` for one without offset, ``"date"`` for a bare calendar
    date, ``"invalid"`` for anything else (including impossible dates).

[function] _to_utc_instant

Convert a bare date or offset date-time to a UTC instant.

Args:
    val: Timestamp string.

Returns:
    The instant in UTC (a bare date is the start of that day), or None
    for any other form.

[class] Diagnostic

OKF validation error or warning.

[function] undecodable_diagnostic

Build the F001 diagnostic for a file that is not valid UTF-8.

Args:
    path: Relative file path (for messages).

Returns:
    F001 Diagnostic.

[function] _has_type

Return True if a frontmatter carries a non-empty `type`.

Args:
    frontmatter: Parsed frontmatter.

Returns:
    False when `type` is absent, null or blank.

[function] check_core_concept

Check OKF core rules on a concept file.

Args:
    path: Relative file path (for messages).
    frontmatter: Parsed frontmatter, or None if absent/invalid.
    okf_version: Resolved OKF version driving the base (see
        ``Manifest.resolved_okf_version``). Defaults to ``"0.2"``,
        matching the engine's default when no manifest is loaded
        (SPEC-002 §1). F003/F004/F005 fire from ``"0.2"`` on: a base
        declaring ``"0.1"`` must be validated exactly as before
        v0.2 support was added.
    frontmatter_present: Whether the file opens with a delimited
        frontmatter block (see ``scanner.has_frontmatter_block``). Only
        read from OKF 0.3 on, when ``frontmatter`` is None, to tell a
        file without frontmatter from one whose frontmatter does not
        parse. None (unknown) is read as present, so a caller that does
        not say gets the stricter verdict.
    untyped_level: From OKF 0.3 on, the level (``hygiene.untyped_markdown``)
        for a file

[function] check_core_reserved_index

Check R001 rule on an index.md file.

Before OKF 0.3, only a root index may carry frontmatter, and only the
`okf_version` key. From 0.3 on (§8.1), a root index may carry any keys
(`okf_version`, `title`, `description`, `license`, extension keys), but
its frontmatter must parse as a YAML mapping; a subfolder index still
has no frontmatter.

Args:
    path: Relative file path.
    content: Raw file content.
    is_root_index: True if the file is at a root's directory level.
    okf_version: Resolved OKF version driving the base. Defaults to
        ``"0.2"``.

Returns:
    List of Diagnostic (R001).

[function] check_core_reserved_log

Check R002 rule on a log.md file.

Args:
    path: Relative file path.
    content: Raw file content.
    okf_version: Resolved OKF version driving the base. Defaults to
        ``"0.2"``. From ``"0.3"`` on, frontmatter in log.md is also an
        error (OKF v0.3 §9: `log.md` has no frontmatter).

Returns:
    List of Diagnostic (R002).

[function] dispatch_reserved_file

Route a file to its reserved-file check, or signal it is a concept file.

Single source of truth for "is this file reserved, and if so which rule
applies": both the manifest-driven path (``validate_file``) and the
manifest-less path (``run_audit``) must go through this instead of each
deciding independently which names are reserved — that duplication is
what let F001 fire on reserved files in the manifest-less audit path.

Args:
    path: Relative file path (for diagnostic messages).
    file_path: Absolute path of the file; its basename is matched
        against ``reserved_files``.
    content: Raw file content.
    reserved_files: Mapping with "index"/"log" keys to their configured
        filename. Pass ``manifest.base.reserved_files`` when a manifest
        is loaded, ``DEFAULT_RESERVED_FILES`` otherwise.
    is_root: True if the file sits directly under the applicable root
        (manifest root, or bundle root when there is no manifest). Only
        affects R001's root exempti

[function] _resolve_type

Resolve a declared type to a canonical profile key.

Priority: exact match → case-insensitive → aliases (case-insensitive).

Args:
    val_type: Value of the type field in the frontmatter.
    profile: Profile configuration.

Returns:
    Tuple (type_key, f106_message) where type_key is None if not found.

[function] _check_date_fields

Check the ISO calendar format of `profile.date_fields` (S102).

Args:
    path: Relative file path.
    frontmatter: Parsed frontmatter (not None).
    profile: Profile configuration.

Returns:
    List of Diagnostic (S102).

[function] check_profile

Check profile rules on a concept file.

Args:
    path: Relative file path.
    frontmatter: Parsed frontmatter (not None).
    profile: Profile configuration.

Returns:
    List of Diagnostic (F101, F102, F105, F106, S102).

[function] check_hygiene_unknown_fields

Check for unknown frontmatter fields (F201).

Args:
    path: Relative file path.
    frontmatter: Parsed frontmatter.
    type_cfg: Configuration of the resolved type.
    level: Control level (off | warn | error).

Returns:
    List of Diagnostic (F201).

[function] _verified_entries

Normalise `verified` for iteration, without flagging its own shape.

SPEC-002 §5: `verified` is either a list of `{by, at}` events, or a bare
mapping (single verifier, no list dash) that MUST be treated as a
one-element list and MUST NOT be flagged for taking that shorthand form.

Args:
    raw: Raw value of the `verified` field, or None if absent.

Returns:
    List of verifier mappings to inspect (empty if absent or malformed).

[function] _timestamp_keys

List the timestamp keys other than ``generated.at``/``verified[].at``.

Args:
    frontmatter: Parsed frontmatter.

Returns:
    ``(label, raw value)`` pairs for ``stale_after``,
    ``sources[].last_modified`` and ``usage_window.from``/``to`` that are
    present.

[function] _check_s207_attested_computation

Check the `Attested Computation` contract shape (S207).

Args:
    path: Relative file path.
    frontmatter: Parsed frontmatter of an `Attested Computation` concept.
    safe_body: Markdown body with code spans/fences blanked.
    severity: Severity to attach to each diagnostic (warning | error).
    required_optional: True from OKF v0.3 on, where a `parameters`
        entry needs only `name` and `type` (`required` defaults to
        `false`, §10.2).

Returns:
    List of Diagnostic (S207).

[function] check_hygiene_okf_v02_shapes

Check OKF v0.2 shape hygiene rules (S203-S207, S210).

Args:
    path: Relative file path.
    frontmatter: Parsed frontmatter (not None).
    safe_body: Markdown body with code spans/fences blanked.
    level: Control level (off | warn | error), from
        `hygiene.okf_v02_shapes`.
    type_cfg: Resolved profile type configuration, if any. Used to
        neutralise S203 when the type declares a `status_values`
        controlled vocabulary (the producer's profile overrides the
        spec's default `status` vocabulary).
    date_fields: `profile.date_fields`, if a profile is declared. Used
        to avoid double-reporting `stale_after` when it is already
        covered by S102.
    okf_version: Resolved OKF version driving the base. Defaults to
        `"0.2"`. S203-S207 fire from `"0.2"` on: a base declaring
        `"0.1"` must be validated exactly as before v0.2 support was
        added. From `"0.3"` on, S206 accepts any `<scheme>:<id>` actor
        and S207 no longer requi

[function] check_hygiene_legacy_forms

Check for residual OKF v0.1 forms in a v0.2+ base (S208).

From OKF 0.3 on, a bare date is a valid timestamp (§5) and is no longer
reported; `timestamp` and `# Citations` still are.

Args:
    path: Relative file path.
    frontmatter: Parsed frontmatter (not None).
    safe_body: Markdown body with code spans/fences blanked.
    level: Control level (off | warn | error), from
        `hygiene.legacy_forms`.
    declared_okf_version: `manifest.okf_version` (the raw declared
        value, not the resolved one). S208 must stay silent on a base
        with no manifest or no declared version — resolving to "0.2"
        there would flag `timestamp` fields that predate v0.2 support
        entirely, exactly what this rule must avoid.
    type_cfg: Resolved profile type configuration, if any. Neutralises
        the `timestamp` sub-check when the field is declared in the
        type's `required` or `optional` list.

Returns:
    List of Diagnostic (S208).

[function] check_hygiene_stale_content

Check whether `stale_after` has been reached or passed (S209).

Instants are compared in UTC: a bare date is the start of that day.

Args:
    path: Relative file path.
    frontmatter: Parsed frontmatter (not None).
    level: Control level (off | warn | error), from
        `hygiene.stale_content`.
    okf_version: Resolved OKF version driving the base. Defaults to
        `"0.2"`. S209 fires from `"0.2"` on, consistent with the rest
        of the OKF v0.2 shape family.
    evaluation_date: Date or date-time to evaluate staleness against
        (a date is the start of that day in UTC, a naive date-time is
        read as UTC). Defaults to the current instant in UTC when
        omitted; injectable so callers (and tests) can obtain
        reproducible verdicts.

Returns:
    List of Diagnostic (S209).

[function] check_hygiene_links

Check for broken or ambiguous links (L001, L002, L003).

Args:
    path: Relative file path.
    wikilinks: List of extracted WikiLinks.
    md_links: List of extracted MarkdownLinks.
    external_refs: Allowed out-of-base file names (lowercased).
    level: Control level (off | warn | error).

Returns:
    List of Diagnostic (L001, L002, L003).

[function] _net_content_lines

Count non-blank body lines after stripping the frontmatter block.

Args:
    content: Full raw file content, frontmatter included.

Returns:
    Number of body lines that are not blank/whitespace-only.

[function] check_hygiene_structure

Check whether the file is a semantic-cohesion split candidate (S202).

Gates (all must pass for the check to fire):
- length: net content lines > split_config.min_lines
- type: declared `type` not in split_config.exempt_types
- path: not matched by split_config.exempt_paths
- cohesion: more than one connected component at split_config.tau

Args:
    path: Relative file path.
    file_path: Absolute path of the file (for path-exemption matching).
    applicable_root: Manifest root the file belongs to.
    content: Full raw file content, frontmatter included.
    frontmatter: Parsed frontmatter or None.
    split_config: S202 gate configuration (min_lines, exemptions, tau).
    level: Control level (off | warn | error).

Returns:
    List of Diagnostic (S202).

[function] check_hygiene_reserved

Check for the presence of reserved files in each root (R201).

Args:
    roots: List of base roots.
    reserved_config: Mapping logical_name → filename.
    level: Control level (off | warn | error).

Returns:
    List of Diagnostic (R201).

[function] validate_file

Orchestrate the full validation of a markdown file.

Args:
    file_path: Absolute path of the file to validate.
    manifest: Loaded and validated OKF manifest.
    base_index: Base file index (name → paths).

Returns:
    List of Diagnostic (empty if conformant).

[function] run_validate

Orchestrate OKF validation over a list of targets.

When ``vault_index`` is provided it is used as the wikilink resolution
index instead of rebuilding one from the manifest roots, allowing the
caller to pass a vault-wide union index built once for all bundles.

Args:
    manifest_path: Path to the OKF YAML manifest.
    targets: Files or directories to validate. May be relative (e.g. to
        the process CWD); resolved to absolute internally to match the
        manifest's own resolved roots.
    vault_index: Pre-built file index (stem → list of relative paths).
        When provided, the per-manifest index build is skipped.

Returns:
    Tuple (list of diagnostics, exit code 0 or 1).

Raises:
    ManifestError: If the manifest is invalid or unreadable.
````

## Content

Excerpt of `src/okfoo/validate.py` (captured at generation).

```python
# Adapted from okflint (https://github.com/mattdav/okflint).
# Copyright (c) 2026, Matthieu Daviaud. MIT License — see LICENSES/okflint-MIT.txt.
"""Normative validation of OKF Markdown files — exit 0 if conformant, 1 otherwise."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any, Literal

from beartype import beartype

from okfoo.cohesion import analyze_cohesion
from okfoo.manifest import (
    HygieneConfig,
    Manifest,
    ManifestError,
    ProfileConfig,
    SplitConfig,
    TypeConfig,
    load_manifest,
    okf_at_least,
)
from okfoo.scanner import (
    MarkdownLink,
    WikiLink,
    _is_excluded,
    blank_code_spans,
    build_file_index,
    extract_headers,
    extract_markdown_links,
    extract_wikilinks,
    has_frontmatter_block,
    is_dot_path,
    parse_frontmatter,
    read_markdown,
)

# ISO date pattern YYYY-MM-DD
_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _is_calendar_date(val: str) -> bool:
    """Return True if a YYYY-MM-DD string is a real calendar day.

    Args:
        val: String already matching ``_ISO_DATE_RE``.

    Returns:
        False for impossible dates such as ``2026-02-30``.
    """
    try:
        date.fromisoformat(val)
    except ValueError:
        return False
    return True


# ISO 8601 datetime (OKF v0.2 §5, as amended by OKF PR #6): date and time
# separated by `T` or a space, with an optional offset (group 2). Date-only
# strings do not match. The offset is mandatory for a conformant value.
_ISO_DATETIME_RE = re.compile(
    r"^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})?$"
)


def _classify_timestamp(val: str) -> Literal["datetime", "naive", "date", "invalid"]:
    """Classify a frontmatter timestamp value as written.

    Args:
        val: Timestamp string.

    Returns:
        ``"datetime"`` for an ISO 8601 date-time with an explicit offset,
        ``"naive"`` for one without offset, ``"date"`` for a bare calendar
        date, ``"invalid"`` for anything else (including impossible dates).
    """
    if _ISO_DATE_RE.match(val):
        return "date" if _is_calendar_date(val) else "invalid"
    match = _ISO_DATETIME_RE.match(val)
    if match is None:
        return "invalid"
    try:
        datetime.fromisoformat(val)
    except ValueError:
        return "invalid"
    return "datetime" if match.group(2) else "naive"


def _to_utc_instant(val: str) -> datetime | None:
    """Convert a bare date or offset date-time to a UTC instant.

    Args:
        val: Timestamp string.

    Returns:
        The instant in UTC (a bare date is the start of that day), or None
        for any other form.
    """
    kind = _classify_timestamp(val)
    if kind == "date":
        return datetime.fromisoformat(val).replace(tzinfo=UTC)
    if kind == "datetime":
        return datetime.fromisoformat(val).astimezone(UTC)
    return None


# Actor convention (SPEC-002 §4): `<producer>/<version>`, `human:<id>`, or
# `process:<id>`. Existence of the designated identity is never verified.
_ACTOR_RE = re.compile(r"^(?:human:\S+|process:\S+|[^\s/:]+/[^\s/:]+)$")

# Actor convention from OKF v0.3 §7: `<producer>/<version>`, or any
# `<scheme>:<id>` (`human:`, `team:`, `process:` are defined; consumers MUST
# accept other schemes).
_ACTOR_V03_RE = re.compile(r"^(?:[A-Za-z][A-Za-z0-9+.-]*:\S+|[^\s/:]+/[^\s/:]+)$")

# SPEC-002 §5.4's default `status` vocabulary (a SHOULD, not among §11's three
# MUSTs) — overridden by a profile's `status_values` for the concept's type.
_DEFAULT_STATUS_VALUES = frozenset({"draft", "stable", "deprecated"})

# OKF v0.1 default reserved file names, used whenever no manifest overrides
# them via base.reserved_files. Single source of truth: callers with or
# without a loaded manifest must use this instead of re-declaring their own
# reserved-name set.
DEFAULT_RESERVED_FILES: dict[str, str] = {"index": "index.md", "log": "log.md"}

# OKF v0.2's one spec-prescribed concept type (SPEC-002 §7): hardcoded in the
# engine rather than manifest-declared, exactly like the reserved file names
# above are — the vocabulary comes from the spec, not from a producer.
_ATTESTED_COMPUTATION_TYPE = "Attested Computation"

# Re-export for importers (cli.py, audit.py)
__all__ = [
    "DEFAULT_RESERVED_FILES",
    "Diagnostic",
    "ManifestError",
    "dispatch_reserved_file",
    "run_validate",
]


@dataclass
class Diagnostic:
    """OKF validation error or warning."""

    code: str
    tier: str  # "core" | "profile" | "hygiene"
    severity: str  # "error" | "warning"
    file: str
    message: str


# ---------------------------------------------------------------------------
# Stage 1 — OKF core (always active)
# ---------------------------------------------------------------------------


@beartype
def undecodable_diagnostic(path: str) -> Diagnostic:
    """Build the F001 diagnostic for a file that is not valid UTF-8.

    Args:
        path: Relative file path (for messages).

    Returns:
        F001 Diagnostic.
    """
    return Diagnostic(
        code="F001",
        tier="core",
        severity="error",
        file=path,
        message="file is not valid UTF-8, frontmatter unparsable",
    )


def _has_type(frontmatter: dict[str, Any]) -> bool:
    """Return True if a frontmatter carries a non-empty `type`.

    Args:
        frontmatter: Parsed frontmatter.

    Returns:
        False when `type` is absent, null or blank.
    """
    value = frontmatter.get("type")
    return value is not None and str(value).strip() != ""


@beartype
def check_core_concept(
    path: str,
    frontmatter: dict[str, Any] | None,
    *,
    okf_version: str = "0.2",
    frontmatter_present: bool | None = None,
    untyped_level: Literal["off", "warn", "error"] = "warn",
) -> list[Diagnostic]:
    """Check OKF core rules on a concept file.

    Args:
        path: Relative file path (for messages).
        frontmatter: Parsed frontmatter, or None if absent/invalid.
        okf_version: Resolved OKF version driving the base (see
            ``Manifest.resolved_okf_version``). Defaults to ``"0.2"``,
            matching the engine's default when no manifest is loaded
            (SPEC-002 §1). F003/F004/F005 fire from ``"0.2"`` on: a base
            declaring ``"0.1"`` must be validated exactly as before
            v0.2 support was added.
        frontmatter_present: Whether the file opens with a delimited
            frontmatter block (see ``scanner.has_frontmatter_block``). Only
            read from OKF 0.3 on, when ``frontmatter`` is None, to tell a
            file without frontmatter from one whose frontmatter does not
            parse. None (unknown) is read as present, so a caller that does
            not say gets the stricter verdict.
        untyped_level: From OKF 0.3 on, the level (``hygiene.untyped_markdown``)
            for a file without frontmatter (F001) or without `type` (F002).
            Such a file is not a concept and does not break conformance
            (OKF v0.3 §3.2). Ignored before 0.3, where both are errors.

    Returns:
        List of Diagnostic (F001, F002, and — from v0.2 — F003, F004, F005).
    """
    diags: list[Diagnostic] = []
    lenient = okf_at_least(okf_version, "0.3")
    untyped_severity: Literal["warning", "error"] = (
        "error" if untyped_level == "error" else "warning"
    )

    # F001: frontmatter absent or unparsable
    if frontmatter is None:
        if not lenient:
            diags.append(
                Diagnostic(
                    code="F001",
                    tier="core",
                    severity="error",
                    file=path,
                    message="frontmatter absent or unparsable",
                )
            )
        elif frontmatter_present is False:
            if untyped_level != "off":
                diags.append(
                    Diagnostic(
                        code="F001",
                        tier="core",
                        severity=untyped_severity,
                        file=path,
                        message="frontmatter absent: not an OKF concept",
                    )
                )
        else:
            diags.append(
                Diagnostic(
                    code="F001",
                    tier="core",
                    severity="error",
                    file=path,
                    message="frontmatter does not parse as a YAML mapping",
                )
            )
        return diags  # F002-F005 impossible without frontmatter

    # F002: type field absent or empty
    if not _has_type(frontmatter):
        if not lenient:
            diags.append(
                Diagnostic(
                    code="F002",
                    tier="core",
                    severity="error",
                    file=path,
                    message="`type` field absent or empty",
                )
            )
        elif untyped_level != "off":
            diags.append(
                Diagnostic(
                    code="F002",
                    tier="core",
                    severity=untyped_severity,
                    file=path,
                    message="`type` field absent or empty: not an OKF concept",
                )
            )
        if lenient:
            return diags  # not a concept: F003-F005 do not apply

    if not okf_at_least(okf_version, "0.2"):
        return diags

    # F003: `generated` present without `generated.by` (SPEC-002 §3a)
    if "generated" in frontmatter:
        generated = frontmatter["generated"]
        by = generated.get("by") if isinstance(generated, dict) else None
        if not by or str(by).strip() == "":
            diags.append(
                Diagnostic(
                    code="F003",
                    tier="core",
                    severity="error",
                    file=path,
                    message="`generated` present without `generated.by`",
                )
            )

    # F004: `sources` entries without `resource` (SPEC-002 §3a)
    if "sources" in frontmatter:
        sources = frontmatter["sources"]
        if not isinstance(sources, list) or not all(
            isinstance(entry, dict) for entry in sources
        ):
            diags.append(
                Diagnostic(
                    code="F004",
                    tier="core",
                    severity="error",
                    file=path,
                    message="`sources` must be a list of mappings",
                )
            )
        else:
            for index, entry in enumerate(sources):
                resource = entry.get("resource")
                if not resource or str(resource).strip() == "":
                    diags.append(
                        Diagnostic(
                            code="F004",
                            tier="core",
                            severity="error",
                            file=path,
                            message=f"`sources[{index}]` missing `resource`",
                        )
                    )

    # F005: `Attested Computation` concept without `runtime` (SPEC-002 §3a, §7)
    if str(frontmatter.get("type", "")).strip() == _ATTESTED_COMPUTATION_TYPE:
        runtime = frontmatter.get("runtime")
        if not runtime or str(runtime).strip() == "":
            diags.append(
                Diagnostic(
                    code="F005",
                    tier="core",
                    severity="error",
                    file=path,
                    message=(
                        f"`{_ATTESTED_COMPUTATION_TYPE}` concept without `runtime`"
                    ),
                )
            )

    return diags


@beartype
def check_core_reserved_index(
    path: str,
    content: str,
    is_root_index: bool,
    *,
    okf_version: str = "0.2",
) -> list[Diagnostic]:
    """Check R001 rule on an index.md file.

    Before OKF 0.3, only a root index may carry frontmatter, and only the
    `okf_version` key. From 0.3 on (§8.1), a root index may carry any keys
    (`okf_version`, `title`, `description`, `license`, extension keys), but
    its frontmatter must parse as a YAML mapping; a subfolder index still
    has no frontmatter.

    Args:
        path: Relative file path.
        content: Raw file content.
        is_root_index: True if the file is at a root's directory level.
        okf_version: Resolved OKF version driving the base. Defaults to
            ``"0.2"``.

    Returns:
        List of Diagnostic (R001).
    """
    diags: list[Diagnostic] = []
    fm, _ = parse_frontmatter(content)

    if okf_at_least(okf_version, "0.3"):
        if not has_frontmatter_block(content):
            return diags  # no frontmatter → conformant
        if not is_root_index:
            message = "frontmatter forbidden in a subfolder index.md"
        elif fm is None:
            message = "root index.md frontmatter does not parse as a YAML mapping"
        else:
            return diags  # §8.1: any keys allowed at root
        diags.append(
            Diagnostic(
                code="R001",
                tier="core",
                severity="error",
                file=path,
                message=message,
            )
        )
        return diags

    if fm is None:
        return diags  # no frontmatter → conformant

    # Frontmatter present: only allowed at root AND with only okf_version
    allowed_keys = {"okf_version"}
    has_extra_keys = bool(set(fm.keys()) - allowed_keys)

    if not is_root_index or has_extra_keys:
        diags.append(
            Diagnostic(
                code="R001",
                tier="core",
                severity="error",
                file=path,
                message=(
                    "frontmatter forbidden in index.md "
                    "(only `okf_version` allowed at root)"
                ),
            )
        )

    return diags


@beartype
def check_core_reserved_log(
    path: str,
    content: str,
    *,
    okf_version: str = "0.2",
) -> list[Diagnostic]:
    """Check R002 rule on a log.md file.

    Args:
        path: Relative file path.
        content: Raw file content.
        okf_version: Resolved OKF version driving the base. Defaults to
            ``"0.2"``. From ``"0.3"`` on, frontmatter in log.md is also an
            error (OKF v0.3 §9: `log.md` has no frontmatter).

    Returns:
        List of Diagnostic (R002).
    """
    diags: list[Diagnostic] = []
    if okf_at_least(okf_version, "0.3") and has_frontmatter_block(content):
        diags.append(
            Diagnostic(
                code="R002",
                tier="core",
                severity="error",
                file=path,
                message="frontmatter forbidden in log.md",
            )
        )
    _, body = parse_frontmatter(content)
    safe_body = blank_code_spans(body)
    headers = extract_headers(safe_body)

    for h in headers:
        if h.level == 2 and not re.match(r"^\d{4}-\d{2}-\d{2}$", h.text):
            diags.append(
                Diagnostic(
                    code="R002",
                    tier="core",
                    severity="error",
                    file=path,
                    message=f"non-ISO date heading in log.md: `{h.text}`",
                )
            )

    return diags


@beartype
def dispatch_reserved_file(
    path: str,
    file_path: Path,
    content: str,
    *,
    reserved_files: dict[str, str],
    is_root: bool,
    okf_version: str = "0.2",
) -> list[Diagnostic] | None:
    """Route a file to its reserved-file check, or signal it is a concept file.

    Single source of truth for "is this file reserved, and if so which rule
    applies": both the manifest-driven path (``validate_file``) and the
    manifest-less path (``run_audit``) must go through this instead of each
    deciding independently which names are reserved — that duplication is
    what let F001 fire on reserved files in the manifest-less audit path.

    Args:
        path: Relative file path (for diagnostic messages).
        file_path: Absolute path of the file; its basename is matched
```
