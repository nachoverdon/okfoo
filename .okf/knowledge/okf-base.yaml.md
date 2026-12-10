---
type: Configuration
title: okf-base.yaml
description: Configuration file okf-base.yaml (yaml).
resource: /okf-base.yaml
tags:
- yaml
- configuration
generated:
  by: okfoo/scanner
  at: '2026-12-10T12:20:24+00:00'
sources:
- id: source
  resource: /okf-base.yaml
  title: okf-base.yaml
  last_modified: '2026-12-10T12:20:24+00:00'
x-okfoo-source-hash: a192fff6cfcacfcc12a6f8f1f465b76398713e0c2b859e1dd4c83029a34eea53
okf_id: okf_9bb6c7e53bb5d9a77c7d496bc209e30a
---

# Overview

Auto-generated concept for `okf-base.yaml`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Configuration |
| Language | yaml |
| Path | `okf-base.yaml` |
| Bytes | 3327 |
| Lines | 85 |

## Content

Excerpt of `okf-base.yaml` (captured at generation).

```yaml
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
    API:
      required: [type]
      optional: [title, description, resource, tags, sources, generated, verified,
                 status, superseded_by, stale_after, okf_id,
                 x-okfoo-source-hash, x-okfoo-api-source, x-okfoo-api-symbol]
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
      required: [type]
      optional: [title, description, tags, generated, verified, status, okf_id,
                 memory_state, memory_confidence, memory_relation, memory_review,
                 x-okfoo-idempotency-key]
      status_values: [draft, stable, deprecated]
    Feedback:
      required: [type]
      optional: [title, description, tags, generated, verified, status, okf_id,
                 memory_state, memory_confidence, memory_relation, memory_review,
                 x-okfoo-idempotency-key]
      status_values: [draft, stable, deprecated]

hygiene:
  broken_links: warn
  # The self-bundle is generated file-by-file, so split analysis is not
  # meaningful here; keep it off for the dogfood base.
  split_candidates: off
  reserved_files: off
  unknown_fields: warn
  okf_v02_shapes: warn
  legacy_forms: off
  stale_content: warn
  untyped_markdown: warn
```
