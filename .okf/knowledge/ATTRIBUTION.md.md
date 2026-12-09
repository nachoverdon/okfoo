---
type: Document
title: ATTRIBUTION.md
description: Document file ATTRIBUTION.md (markdown).
resource: /ATTRIBUTION.md
tags:
- markdown
- document
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /ATTRIBUTION.md
  title: ATTRIBUTION.md
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: dc25d6b1dfe96ed69b824053baf14d2d84fb0b4f19712f1bcf0433851dff9c63
okf_id: okf_30552ee157d38dc826a858609895337b
---

# Overview

Auto-generated concept for `ATTRIBUTION.md`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Document |
| Language | markdown |
| Path | `ATTRIBUTION.md` |
| Bytes | 1785 |
| Lines | 50 |

## Content

Excerpt of `ATTRIBUTION.md` (captured at generation).

```markdown
# Attribution

`okfoo` is a Python merge of two upstream projects. The MIT license of this
repository applies to the combined work; the upstream notices below are kept
for compliance and provenance.

## superops-team/okf — Apache License 2.0

<https://github.com/superops-team/okf>

The generation, document-import, search, vector, MCP, identity and temporal
memory features were ported from the Go implementation. The original work is
licensed under the Apache License, Version 2.0; a copy of the license is
available at <https://www.apache.org/licenses/LICENSE-2.0>.

Ported concepts include: Git scanning and incremental sync, the
frontmatter/provenance/trust/lifecycle model, BM25 + semantic hybrid retrieval
with weighted RRF, heading-aware chunking, stable concept identity, the
temporal-memory review workflow, and the MCP tool surface.

## okflint — MIT License

<https://github.com/mattdav/okflint>
Fork: <https://github.com/bramtenhove/okflint> (branch `feat/okf-0.3`)

Copyright (c) Matthieu Daviaud and contributors.

The following modules are adapted, substantially unchanged, from okflint and
retain its MIT license:

- `src/okfoo/scanner.py`
- `src/okfoo/manifest.py`
- `src/okfoo/validate.py`
- `src/okfoo/audit.py`
- `src/okfoo/cohesion.py`
- `src/okfoo/index.py`
- `src/okfoo/vault.py`

## OKF specification — v0.3

<https://github.com/open-knowledge-format/open-knowledge-format>

The specification text is not redistributed here; the implementation follows
OKF v0.3 semantics. See the upstream repository for the normative document.

## Python dependencies

`okfoo` depends on `beartype` (MIT), `PyYAML` (MIT), and optionally
`pypdf`, `python-docx`, `openpyxl`, `python-pptx`, `markdownify`,
`sentence-transformers` and `numpy`. Each retains its own license.
```
