---
type: Document
title: API.md
description: Document file docs/API.md (markdown).
resource: /docs/API.md
tags:
- markdown
- document
generated:
  by: okfoo/scanner
  at: '2026-12-10T13:34:30+00:00'
sources:
- id: source
  resource: /docs/API.md
  title: docs/API.md
  last_modified: '2026-12-10T13:34:30+00:00'
x-okfoo-source-hash: 8312f6ab7464eef88d5d3e797d8ac3b76ac849c5f72c152a70f52519d53dea8a
---

# Overview

Auto-generated concept for `docs/API.md`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Document |
| Language | markdown |
| Path | `docs/API.md` |
| Bytes | 6257 |
| Lines | 69 |

## Content

Excerpt of `docs/API.md` (captured at generation).

```markdown
# Public API

`okfoo` is CLI-first, but the library surface is supported and versioned too.
This page defines what is **stable**, what is internal, and how changes are
made.

## Stability levels

| Level | Meaning |
| --- | --- |
| **Stable** | Listed below. Covered by semantic versioning and the deprecation policy. |
| **Plugin API** | `okfoo.plugins` with `PLUGIN_API_VERSION`; versioned separately. |
| **Internal** | Any module, name or CLI output not listed here. May change in a minor release. |

The stable surface is the names in each module's `__all__`. All stable modules
live in the `okfoo` package and ship `py.typed`.

## Stable modules

| Module | Stable names |
| --- | --- |
| `okfoo` | `__okf_version__`, `__version__` |
| `okfoo.agent` | `ALL_CLIENTS`, `Action`, `ActionKind`, `Client`, `Clients`, `apply`, `plan`, `remove`, `status` |
| `okfoo.audit` | `AuditError`, `FileReport`, `OkfStatus`, `analyze_file`, `compute_stats`, `get_okf_status`, `run_audit` |
| `okfoo.bench` | `BenchResult`, `Budget`, `benchmark`, `budget_failures`, `format_table`, `load_budget` |
| `okfoo.cache` | `CACHE_VERSION`, `ValidationCache`, `cache_key`, `run_validate_cached` |
| `okfoo.capture` | `CAPTURE_ACTOR`, `CaptureError`, `CaptureResult`, `append_log`, `capture_feedback`, `capture_note`, `slugify` |
| `okfoo.cohesion` | `CohesionResult`, `Component`, `Section`, `analyze_cohesion`, `build_similarity_matrix`, `compute_tfidf_vectors`, `find_components`, `merge_micro_sections`, `split_into_sections`, `tokenize` |
| `okfoo.dashboard` | `build_graph`, `build_status`, `make_server`, `serve` |
| `okfoo.doctor` | `Check`, `CheckStatus`, `exit_code`, `run_checks` |
| `okfoo.embeddings` | `DEFAULT_HASH_DIMENSION`, `DEFAULT_MODEL`, `DEFAULT_ONNX_CACHE`, `DEFAULT_ONNX_MODEL_FILE`, `DEFAULT_ONNX_TOKENIZER_FILE`, `Embedder`, `HashingEmbedder`, `OnnxMiniLmEmbedder`, `SentenceTransformerEmbedder`, `get_embedder` |
| `okfoo.eval` | `Aggregate`, `CaseResult`, `EvalCase`, `EvalReport`, `GoldenSet`, `GroupedAggregate`, `GroupedCaseResult`, `GroupedEvalReport`, `Strategy`, `evaluate`, `evaluate_grouped` |
| `okfoo.generate` | `API_CONCEPT_TYPE`, `ApiSymbol`, `DEFAULT_API_MAX_PER_FILE`, `DEFAULT_API_MIN_LINES`, `DEFAULT_OUTPUT`, `DEFAULT_STATE`, `DocComment`, `GenerateReport`, `SourceFile`, `api_concept_path_for`, `classify`, `concept_path_for`, `extract_api_symbols`, `extract_documentation`, `extract_symbols`, `generate`, `git_changed_files`, `git_head`, `git_root`, `install_hook`, `load_state`, `prune_orphans`, `render_api_concept`, `render_source_concept`, `save_state`, `scan_files`, `uninstall_hook` |
| `okfoo.identity` | `EnsureReport`, `ID_RE`, `IdentityError`, `URI_PREFIX`, `derive_id`, `ensure_ids`, `is_valid_id`, `resolve_ref` |
| `okfoo.importer` | `ImportError_`, `ImportResult`, `SUPPORTED_EXTENSIONS`, `chunk_markdown`, `convert`, `import_document`, `import_documents`, `import_url`, `validate_url` |
| `okfoo.index` | `IndexEntry`, `build_index_content`, `generate_indexes` |
| `okfoo.manifest` | `BaseConfig`, `HygieneConfig`, `Manifest`, `ManifestError`, `ProfileConfig`, `RootConfig`, `SplitConfig`, `TypeConfig`, `load_manifest`, `okf_at_least` |
| `okfoo.mcp` | `BundleInput`, `LEGACY_PROTOCOL_VERSION`, `MISSING_CLIENT_CAPABILITY_CODE`, `MODERN_ONLY_METHODS`, `MODERN_PROTOCOL_VERSION`, `MODERN_TOOL_NAMES`, `PROMPTS`, `PROTOCOL_VERSION`, `Prompt`, `SERVER_NAME`, `SERVER_VERSION`, `SKILLS_EXTENSION_ID`, `SKILL_MARKDOWN`, `SKILL_URI`, `ServerState`, `TOOLS`, `Tool`, `UNSUPPORTED_PROTOCOL_VERSION_CODE`, `handle_request`, `serve` |
| `okfoo.mcp_http` | `LOCAL_HOSTS`, `MAX_BODY_BYTES`, `is_loopback_host`, `make_server`, `serve_http` |
| `okfoo.memory` | `DURABLE_TYPES`, `MemoryError_`, `MemoryState`, `MemoryView`, `RelationKind`, `build_view`, `review`, `review_queue`, `view_memories` |
| `okfoo.parser` | `ConceptParseError`, `dump_frontmatter`, `iter_concept_files`, `load_bundle`, `new_concept`, `parse_concept`, `serialize_concept`, `write_concept` |
| `okfoo.plugins` | `EMBEDDER_FACTORY`, `IMPORTER`, `MCP_HANDLER`, `PLUGIN_API_VERSION`, `Plugin`, `PluginRegistry`, `PluginTool`, `get_registry`, `load_plugins`, `reset_plugins` |
| `okfoo.scanner` | `Header`, `MarkdownLink`, `WikiLink`, `blank_code_spans`, `build_file_index`, `extract_headers`, `extract_markdown_links`, `extract_wikilinks`, `frontmatter_block`, `has_frontmatter_block`, `is_dot_path`, `parse_frontmatter`, `read_markdown` |
| `okfoo.search` | `BM25Index`, `Channel`, `RRF_K`, `SearchHit`, `SemanticIndex`, `SemanticUnavailable`, `group_hits`, `search`, `tokenize` |
| `okfoo.spec` | `AttesterRef`, `Concept`, `DEFAULT_STATUS`, `ExecutorRef`, `Generated`, `HUMAN_SCHEME`, `KNOWN_ACTOR_SCHEMES`, `Parameter`, `Source`, `TrustTier`, `UsageWindow`, `VALID_STATUSES`, `Verified`, `concept_from_frontmatter`, `concept_relative_path`, `is_human_actor`, `is_valid_actor`, `parse_actor`, `parse_timestamp`, `resolve_target` |
| `okfoo.tool` | `GOVERNANCE_LEVELS`, `ManifestItem`, `ManifestMode`, `code_refs_of`, `context`, `governance_of`, `manifest`, `manifest_item`, `memory_check`, `stale_refs` |
| `okfoo.validate` | `DEFAULT_RESERVED_FILES`, `Diagnostic`, `ManifestError`, `dispatch_reserved_file`, `run_validate` |
| `okfoo.vault` | `BundleEntry`, `VaultConfig`, `VaultError`, `load_vault` |
| `okfoo.vector` | `DEFAULT_INDEX_PATH`, `INDEX_FORMAT_VERSION`, `VectorIndexError`, `VectorItem`, `VectorStore`, `build_and_save`, `build_store`, `search_hits`, `status` |
| `okfoo.watch` | `fingerprint`, `watch` |

## CLI surface

The commands documented in the [CLI reference](CLI.md) are stable. Human-
readable output, diagnostic wording and JSON field ordering may improve in a
minor release; scripts should prefer `--json` where a command offers it and
avoid parsing prose.

## Compatibility

- Python 3.12 and newer, on Linux, macOS and Windows.
- OKF v0.3 semantics are authoritative; the `__okf_version__` constant is
  `"0.3"`.
- The MCP server supports the legacy `2024-11-05` and modern `2026-07-28`
  protocol eras.
- Plugin API version: `1` (`okfoo.plugins.PLUGIN_API_VERSION`).

Changes follow the [deprecation policy](DEPRECATION.md) and are recorded in the
[changelog](https://github.com/nachoverdon/okfoo/blob/master/CHANGELOG.md).
```
