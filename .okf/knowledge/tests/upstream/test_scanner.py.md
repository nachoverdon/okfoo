---
type: Source
title: test_scanner.py
description: Source file tests/upstream/test_scanner.py (python).
resource: /tests/upstream/test_scanner.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /tests/upstream/test_scanner.py
  title: tests/upstream/test_scanner.py
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: 68c3c8fe6543e97ab6ba29e9d165175e130659bed37ea2667ef1906389b0a5a0
okf_id: okf_42b62f25de07e85b825aa1ec216466d1
---

# Overview

Auto-generated concept for `tests/upstream/test_scanner.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/upstream/test_scanner.py` |
| Bytes | 19797 |
| Lines | 512 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| class | `TestParseFrontmatter` | 24 |
| method | `TestParseFrontmatter.test_valid_frontmatter_returns_dict_and_body` | 25 |
| method | `TestParseFrontmatter.test_no_frontmatter_returns_none` | 31 |
| method | `TestParseFrontmatter.test_invalid_yaml_returns_none` | 37 |
| method | `TestParseFrontmatter.test_impossible_calendar_date_kept_as_written` | 43 |
| method | `TestParseFrontmatter.test_parse_frontmatter_keeps_timestamps_as_written` | 50 |
| method | `TestParseFrontmatter.test_non_dict_yaml_returns_none` | 65 |
| method | `TestParseFrontmatter.test_date_coerced_to_iso_string` | 70 |
| class | `TestBlankCodeSpans` | 82 |
| method | `TestBlankCodeSpans.test_inline_code_masked` | 83 |
| method | `TestBlankCodeSpans.test_fenced_code_block_masked` | 88 |
| method | `TestBlankCodeSpans.test_unclosed_fence_masked_to_eof` | 94 |
| method | `TestBlankCodeSpans.test_tilde_fence_masked` | 99 |
| method | `TestBlankCodeSpans.test_regular_content_preserved` | 105 |
| class | `TestExtractWikilinks` | 116 |
| method | `TestExtractWikilinks.test_simple_wikilink_resolved` | 117 |
| method | `TestExtractWikilinks.test_broken_wikilink` | 125 |
| method | `TestExtractWikilinks.test_ambiguous_wikilink` | 129 |
| method | `TestExtractWikilinks.test_wikilink_with_alias` | 134 |
| method | `TestExtractWikilinks.test_wikilink_with_section` | 140 |
| class | `TestExtractMarkdownLinks` | 151 |
| method | `TestExtractMarkdownLinks.test_external_link_not_broken` | 152 |
| method | `TestExtractMarkdownLinks.test_relative_link_existing` | 160 |
| method | `TestExtractMarkdownLinks.test_relative_link_broken` | 168 |
| method | `TestExtractMarkdownLinks.test_extract_markdown_links_angle_brackets_parent_dir_resolved` | 174 |
| method | `TestExtractMarkdownLinks.test_extract_markdown_links_angle_brackets_fragment_resolved` | 187 |
| method | `TestExtractMarkdownLinks.test_extract_markdown_links_percent_encoded_fragment_resolved` | 202 |
| method | `TestExtractMarkdownLinks.test_extract_markdown_links_adr033_forms_missing_broken` | 214 |
| method | `TestExtractMarkdownLinks.test_anchor_link_ignored` | 230 |
| method | `TestExtractMarkdownLinks.test_relative_link_with_anchor_existing` | 236 |
| method | `TestExtractMarkdownLinks.test_relative_link_with_anchor_broken` | 244 |
| method | `TestExtractMarkdownLinks.test_absolute_link_with_anchor_existing` | 250 |
| method | `TestExtractMarkdownLinks.test_link_without_fragment_still_resolved` | 259 |
| method | `TestExtractMarkdownLinks.test_ticket_case_anchor_with_special_chars` | 267 |
| method | `TestExtractMarkdownLinks.test_absolute_link_found_in_other_root` | 281 |
| method | `TestExtractMarkdownLinks.test_absolute_link_missing_in_all_roots` | 292 |
| method | `TestExtractMarkdownLinks.test_mailto_link_not_broken` | 302 |
| method | `TestExtractMarkdownLinks.test_tel_link_not_broken` | 309 |
| method | `TestExtractMarkdownLinks.test_obsidian_scheme_link_not_broken` | 316 |
| method | `TestExtractMarkdownLinks.test_relative_link_neighbor_missing_still_broken` | 325 |
| method | `TestExtractMarkdownLinks.test_relative_link_neighbor_existing_still_not_broken` | 331 |
| method | `TestExtractMarkdownLinks.test_link_forms_existing_target_not_broken` | 340 |
| method | `TestExtractMarkdownLinks.test_link_forms_missing_target_all_broken` | 353 |
| class | `TestBuildFileIndex` | 370 |
| method | `TestBuildFileIndex.test_indexes_md_files` | 371 |
| method | `TestBuildFileIndex.test_duplicate_names_lists_multiple` | 379 |
| class | `TestBuildFileIndexExclude` | 388 |
| method | `TestBuildFileIndexExclude._make_tree` | 389 |
| method | `TestBuildFileIndexExclude.test_venv_pattern_excludes_nested_file` | 401 |
| method | `TestBuildFileIndexExclude.test_venv_pattern_keeps_non_venv_file` | 406 |
| method | `TestBuildFileIndexExclude.test_data_glob_excludes_nested_files` | 412 |
| method | `TestBuildFileIndexExclude.test_data_glob_keeps_root_note` | 418 |
| method | `TestBuildFileIndexExclude.test_cookiecutter_pattern_excludes_template` | 423 |
| method | `TestBuildFileIndexExclude.test_no_exclude_patterns_unchanged` | 432 |
| method | `TestBuildFileIndexExclude.test_root_without_patterns_unaffected` | 438 |
| class | `TestExtractHeaders` | 457 |
| method | `TestExtractHeaders.test_extracts_h1_and_h2` | 458 |
| method | `TestExtractHeaders.test_header_in_code_not_extracted` | 466 |
| class | `TestFrontmatterBlock` | 479 |
| method | `TestFrontmatterBlock.test_returns_block_as_written` | 480 |
| method | `TestFrontmatterBlock.test_returns_unparsable_block` | 487 |
| method | `TestFrontmatterBlock.test_none_without_block` | 492 |
| class | `TestIsDotPath` | 497 |
| method | `TestIsDotPath.test_file_in_dot_directory` | 498 |
| method | `TestIsDotPath.test_dot_file` | 501 |
| method | `TestIsDotPath.test_regular_file` | 504 |
| method | `TestIsDotPath.test_root_under_dot_directory_does_not_count` | 507 |
| method | `TestIsDotPath.test_path_outside_root` | 511 |

## Content

Excerpt of `tests/upstream/test_scanner.py` (captured at generation).

```python
"""Tests for Markdown file scanning primitives."""

from __future__ import annotations

from pathlib import Path

from okfoo.scanner import (
    blank_code_spans,
    build_file_index,
    extract_headers,
    extract_markdown_links,
    extract_wikilinks,
    frontmatter_block,
    has_frontmatter_block,
    is_dot_path,
    parse_frontmatter,
)

# ---------------------------------------------------------------------------
# parse_frontmatter
# ---------------------------------------------------------------------------


class TestParseFrontmatter:
    def test_valid_frontmatter_returns_dict_and_body(self) -> None:
        content = "---\ntype: Reference\n---\n# Body\n"
        fm, body = parse_frontmatter(content)
        assert fm == {"type": "Reference"}
        assert "# Body" in body

    def test_no_frontmatter_returns_none(self) -> None:
        content = "# No frontmatter\n"
        fm, body = parse_frontmatter(content)
        assert fm is None
        assert body == content

    def test_invalid_yaml_returns_none(self) -> None:
        # colons inside a plain scalar can confuse PyYAML
        content = "---\nkey: [unclosed\n---\n# Body\n"
        fm, _ = parse_frontmatter(content)
        assert fm is None

    def test_impossible_calendar_date_kept_as_written(self) -> None:
        # Valid YAML: an impossible date is a value for the rules, not F001.
        content = "---\ntype: Reference\ncreated: 2026-02-30\n---\n# Body\n"
        fm, body = parse_frontmatter(content)
        assert fm == {"type": "Reference", "created": "2026-02-30"}
        assert body == "# Body\n"

    def test_parse_frontmatter_keeps_timestamps_as_written(self) -> None:
        content = (
            "---\ntype: Reference\n"
            "stale_after: 2026-01-01T00:00:00Z\n"
            "other: 2026-01-01 00:00:00+00:00\n"
            "day: 2026-01-01\n---\n"
        )
        fm, _ = parse_frontmatter(content)
        assert fm == {
            "type": "Reference",
            "stale_after": "2026-01-01T00:00:00Z",
            "other": "2026-01-01 00:00:00+00:00",
            "day": "2026-01-01",
        }

    def test_non_dict_yaml_returns_none(self) -> None:
        content = "---\n- item1\n- item2\n---\n# Body\n"
        fm, _ = parse_frontmatter(content)
        assert fm is None

    def test_date_coerced_to_iso_string(self) -> None:
        content = "---\ntype: JournalEntry\ncreated: 2026-05-01\n---\n"
        fm, _ = parse_frontmatter(content)
        assert fm is not None
        assert fm["created"] == "2026-05-01"


# ---------------------------------------------------------------------------
# blank_code_spans
# ---------------------------------------------------------------------------


class TestBlankCodeSpans:
    def test_inline_code_masked(self) -> None:
        content = "See `[[wikilink]]` here"
        result = blank_code_spans(content)
        assert "[[wikilink]]" not in result

    def test_fenced_code_block_masked(self) -> None:
        content = "```\n[[NotALink]]\n```\n# Real"
        result = blank_code_spans(content)
        assert "[[NotALink]]" not in result
        assert "# Real" in result

    def test_unclosed_fence_masked_to_eof(self) -> None:
        content = "Before\n```\n[[Link]]\nmore content"
        result = blank_code_spans(content)
        assert "[[Link]]" not in result

    def test_tilde_fence_masked(self) -> None:
        content = "~~~\n[[TildeLink]]\n~~~\nOutside"
        result = blank_code_spans(content)
        assert "[[TildeLink]]" not in result
        assert "Outside" in result

    def test_regular_content_preserved(self) -> None:
        content = "Normal [[wikilink]] here"
        result = blank_code_spans(content)
        assert "[[wikilink]]" in result


# ---------------------------------------------------------------------------
# extract_wikilinks
# ---------------------------------------------------------------------------


class TestExtractWikilinks:
    def test_simple_wikilink_resolved(self) -> None:
        index = {"Note": ["Note.md"]}
        links = extract_wikilinks("See [[Note]] here", index)
        assert len(links) == 1
```
