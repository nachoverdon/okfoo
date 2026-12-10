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
  at: '2026-12-10T10:21:25+00:00'
sources:
- id: source
  resource: /ATTRIBUTION.md
  title: ATTRIBUTION.md
  last_modified: '2026-12-10T10:21:25+00:00'
x-okfoo-source-hash: 4a6d8325b7cb7b429e4004fc34bac34f1114642b9a873be4fd9ae4c5364b1f7e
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
| Bytes | 4393 |
| Lines | 102 |

## Content

Excerpt of `ATTRIBUTION.md` (captured at generation).

```markdown
# Attribution and license compliance

`okfoo` is a Python merge of two upstream projects. The project as a whole is
distributed under the **MIT License** (see `LICENSE`). The upstream works it
adapts or reimplements are permissive and are credited below.

Compliance artifacts shipped with the project:

- [`LICENSE`](LICENSE) — MIT license for okfoo.
- [`NOTICE`](NOTICE) — attribution and statement of changes.
- [`LICENSES/Apache-2.0.txt`](LICENSES/Apache-2.0.txt) — full Apache-2.0 text.
- [`LICENSES/okflint-MIT.txt`](LICENSES/okflint-MIT.txt) — full okflint MIT text.

## superops-team/okf — Apache License 2.0

<https://github.com/superops-team/okf>

The generation, document-import, search, vector, MCP, identity and temporal
memory features were **reimplemented in Python** from the Go implementation.
The original work is licensed under the Apache License, Version 2.0. A full
copy of the license is included at `LICENSES/Apache-2.0.txt`.

Ported concepts include: Git scanning and incremental sync, the
frontmatter/provenance/trust/lifecycle model, BM25 + semantic hybrid retrieval
with weighted RRF, heading-aware chunking, stable concept identity, the
temporal-memory review workflow, and the MCP tool surface.

Changes from the original: the code was translated to Python, restructured
around the OKF v0.3 model, and extended with a unified CLI, JSON vector store,
polling watcher, capture tools and dashboard. No upstream `NOTICE` file was
present in the source repository.

## okflint — MIT License

<https://github.com/mattdav/okflint>
Fork: <https://github.com/bramtenhove/okflint> (branch `feat/okf-0.3`)

Copyright (c) 2026, Matthieu Daviaud

The following modules are adapted from okflint and retain its MIT license. The
full MIT text is included at `LICENSES/okflint-MIT.txt`:

- `src/okfoo/scanner.py`
- `src/okfoo/manifest.py`
- `src/okfoo/validate.py`
- `src/okfoo/audit.py`
- `src/okfoo/cohesion.py`
- `src/okfoo/index.py`
- `src/okfoo/vault.py`

The adapted upstream test suite lives in `tests/upstream/` (package name
changed from `okflint` to `okfoo`; assertions unchanged).

Changes from the original: modules were renamed into the `okfoo` package and
integrated with the shared spec model, CLI, vector index and MCP surface.

## OKF specification — v0.3

<https://github.com/open-knowledge-format/open-knowledge-format>

The normative specification text is **not redistributed** here; the
implementation follows OKF v0.3 semantics and links to the upstream document.

## Direct Python dependencies

No dependency is vendored or modified. Each is installed separately and keeps
its own license.

| Package | License (SPDX) | Role |
| --- | --- | --- |
| `beartype` | MIT | runtime type checking |
| `PyYAML` | MIT | frontmatter/manifest parsing |
| `pypdf` (extra) | BSD-3-Clause | PDF import |
| `python-docx` (extra) | MIT | DOCX import |
| `openpyxl` (extra) | MIT | XLSX import |
| `python-pptx` (extra) | MIT | PPTX import |
| `markdownify` (extra) | MIT | HTML import |
| `sentence-transformers` (extra) | Apache-2.0 | semantic embeddings |
| `onnxruntime` (extra) | MIT | ONNX inference |
| `tokenizers` (extra) | Apache-2.0 | MiniLM tokenization |
| `huggingface-hub` (extra) | Apache-2.0 | model download/cache |
| `numpy` (extra) | BSD-3-Clause | numerical support |
| `pytest`, `pytest-cov` (dev) | MIT | tests |
| `ruff` (dev) | MIT | lint/format |
| `mypy` (dev) | MIT | type checking |
| `types-PyYAML` (dev) | Apache-2.0 | type stubs |
| Calibre `ebook-convert` (optional external) | GPL-3.0 | MOBI/AZW import, invoked as a separate process; not bundled or linked |

Transitive dependencies (for example `torch` and `transformers` under the
`semantic` extra) retain their own permissive licenses.

## Policy statement

- All adapted or reimplemented upstream code is **MIT** or **Apache-2.0**.
- No GPL, LGPL, AGPL or SSPL source is included in this repository.
- Runtime dependencies are MIT, BSD-3-Clause or Apache-2.0. Dev-only
  transitive dependencies may carry other permissive or weak-copyleft licenses
  (for example `pathspec`, MPL-2.0, via `mypy`); they are not bundled in the
  wheel or sdist. Calibre is an optional external GPL-3.0 program invoked via
  `ebook-convert` for MOBI/AZW input; it is not bundled, linked or required.
- Required copyright notices and license texts are preserved in `NOTICE` and
  `LICENSES/`.
```
