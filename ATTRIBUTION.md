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
