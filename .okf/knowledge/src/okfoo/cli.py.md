---
type: Source
title: cli.py
description: Source file src/okfoo/cli.py (python).
resource: /src/okfoo/cli.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:10:16+00:00'
sources:
- id: source
  resource: /src/okfoo/cli.py
  title: src/okfoo/cli.py
  last_modified: '2026-12-09T22:10:16+00:00'
x-okfoo-source-hash: 78aa82e58b314138c255a814094eeb1e7a3525643d8e72023f4c534156e04f74
okf_id: okf_28c0e08bc48f53279963125aa1b74b0b
---

# Overview

Auto-generated concept for `src/okfoo/cli.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `src/okfoo/cli.py` |
| Bytes | 56151 |
| Lines | 1524 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_print_audit_stats` | 150 |
| function | `_aggregate_audit_stats` | 178 |
| function | `_write_audit_report` | 201 |
| function | `_diff_indexes` | 213 |
| function | `_vault_index` | 235 |
| function | `_validate_full_vault` | 249 |
| function | `_cmd_validate` | 306 |
| function | `_cmd_validate_manifest` | 374 |
| function | `_cmd_audit` | 390 |
| function | `_index_one` | 496 |
| function | `_cmd_index` | 517 |
| function | `_cmd_init` | 556 |
| function | `_cmd_sync` | 579 |
| function | `_cmd_watch` | 603 |
| function | `_cmd_add` | 614 |
| function | `_cmd_prune` | 634 |
| function | `_default_index_path` | 648 |
| function | `_embedder_for_store` | 652 |
| function | `_cmd_search` | 660 |
| function | `_cmd_status` | 745 |
| function | `_cmd_graph` | 771 |
| function | `_dot_escape` | 807 |
| function | `_cmd_export` | 811 |
| function | `_cmd_doctor` | 844 |
| function | `_cmd_manifest` | 872 |
| function | `_cmd_context` | 915 |
| function | `_cmd_mcp` | 928 |
| function | `_cmd_identity` | 938 |
| function | `_cmd_memory` | 972 |
| function | `_cmd_capture` | 1004 |
| function | `_cmd_hook` | 1034 |
| function | `_cmd_vector` | 1052 |
| function | `_cmd_eval` | 1098 |
| function | `_cmd_agent` | 1164 |
| function | `_cmd_dashboard` | 1194 |
| function | `build_parser` | 1205 |
| function | `main` | 1515 |

## Content

Excerpt of `src/okfoo/cli.py` (captured at generation).

```python
"""Unified ``okfoo`` command-line interface.

Merges the okflint validator/audit/index commands with okf's generate, import,
search, MCP, identity, memory and Git-hook commands into one entry point.
"""

from __future__ import annotations

import argparse
import dataclasses
import difflib
import json
import sys
from datetime import date
from pathlib import Path
from typing import Any

from beartype import beartype

from okfoo import __version__
from okfoo import agent as agent_mod
from okfoo.audit import AuditError, run_audit
from okfoo.capture import CaptureError, append_log, capture_feedback, capture_note
from okfoo.dashboard import build_graph
from okfoo.dashboard import serve as serve_dashboard
from okfoo.doctor import exit_code as doctor_exit_code
from okfoo.doctor import run_checks as run_doctor_checks
from okfoo.embeddings import Embedder, get_embedder
from okfoo.eval import GoldenSet, evaluate
from okfoo.generate import (
    DEFAULT_OUTPUT,
    generate,
    git_root,
    install_hook,
    prune_orphans,
    uninstall_hook,
)
from okfoo.identity import IdentityError, ensure_ids, resolve_ref
from okfoo.importer import ImportError_, import_documents
from okfoo.index import generate_indexes
from okfoo.manifest import Manifest, ManifestError, RootConfig, load_manifest
from okfoo.mcp import serve
from okfoo.memory import MemoryError_, review, review_queue
from okfoo.parser import load_bundle
from okfoo.scanner import build_file_index
from okfoo.search import BM25Index, SemanticUnavailable, fuse_hits, group_hits
from okfoo.search import search as search_concepts
from okfoo.tool import context as tool_context
from okfoo.tool import manifest as tool_manifest
from okfoo.tool import memory_check
from okfoo.validate import Diagnostic, run_validate
from okfoo.vault import VaultError, load_vault
from okfoo.vector import (
    VectorIndexError,
    VectorStore,
    build_and_save,
    search_hits,
)
from okfoo.vector import status as vector_status
from okfoo.watch import watch

DEFAULT_MANIFEST = Path("okf-base.yaml")

_INIT_MANIFEST = """\
# okf-base.yaml — okfoo manifest (OKF v0.3)
okf_version: "0.3"

base:
  name: "Project knowledge base"
  roots:
    - path: ".okf/knowledge"
      exclude_patterns: [".git/**", ".ignored/**"]
  reserved_files:
    index: "index.md"
    log: "log.md"
  link_resolution:
    scope: base
    external_refs: []

profile:
  date_fields: [created, updated]
  types:
    Source:
      required: [type]
      optional: [title, description, resource, tags, sources, generated, verified,
                 status, superseded_by, stale_after, okf_id,
                 x-okfoo-source-hash]
      status_values: [draft, stable, deprecated]
    Document:
      required: [type]
      optional: [title, description, resource, tags, sources, generated, verified,
                 status, superseded_by, stale_after, okf_id,
                 x-okfoo-source-hash]
      status_values: [draft, stable, deprecated]
    "Document Chunk":
      required: [type]
      optional: [title, description, resource, tags, generated, derived,
                 derived_from, status, okf_id, x-okfoo-source-hash]
      status_values: [draft, stable, deprecated]
    File:
      required: [type]
      optional: [title, description, resource, tags, generated, sources, status,
                 okf_id, verified, superseded_by, stale_after, x-okfoo-source-hash]
      status_values: [draft, stable, deprecated]
    Configuration:
      required: [type]
      optional: [title, description, resource, tags, generated, sources, status,
                 okf_id, verified, superseded_by, stale_after, x-okfoo-source-hash]
      status_values: [draft, stable, deprecated]
    Script:
      required: [type]
      optional: [title, description, resource, tags, generated, sources, status,
                 okf_id, verified, superseded_by, stale_after, x-okfoo-source-hash]
      status_values: [draft, stable, deprecated]
    Query:
      required: [type]
      optional: [title, description, resource, tags, generated, sources, status,
                 okf_id, verified, superseded_by, stale_after, x-okfoo-source-hash]
      status_values: [draft, stable, deprecated]
    Note:
```
