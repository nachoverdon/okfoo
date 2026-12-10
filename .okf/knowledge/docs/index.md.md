---
type: Document
title: index.md
description: Document file docs/index.md (markdown).
resource: /docs/index.md
tags:
- markdown
- document
generated:
  by: okfoo/scanner
  at: '2026-12-10T00:19:12+00:00'
sources:
- id: source
  resource: /docs/index.md
  title: docs/index.md
  last_modified: '2026-12-10T00:19:12+00:00'
x-okfoo-source-hash: 27dc3760acf9b43649bebf8ffc7fd1bcba323782685a4a72d4f0906737b572a5
---

# Overview

Auto-generated concept for `docs/index.md`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Document |
| Language | markdown |
| Path | `docs/index.md` |
| Bytes | 1812 |
| Lines | 65 |

## Content

Excerpt of `docs/index.md` (captured at generation).

```markdown
# okfoo

**An OKF v0.3 knowledge base for Python: generate it from Git, validate it
deterministically, and search it — locally.**

`okfoo` merges the generation, search and agent surface of
[`superops-team/okf`](https://github.com/superops-team/okf) with the
validator/audit/index engine of [`okflint`](https://github.com/mattdav/okflint)
(MIT, credited in [Attribution](https://github.com/nachoverdon/okfoo/blob/master/ATTRIBUTION.md)).

## Install

```bash
uv tool install okfoo
# or
pip install okfoo
```

Optional extras:

```bash
pip install 'okfoo[docs]'       # PDF/DOCX/XLSX/PPTX/HTML import
pip install 'okfoo[semantic]'   # sentence-transformers embeddings
```

## Quick start

```bash
cd /your/repo
okfoo init            # .okf/knowledge + okf-base.yaml (OKF v0.3)
okfoo sync            # generate concepts from the Git tree
okfoo index --apply   # write index.md files
okfoo validate        # conformance gate (exit 0/1)
okfoo search "retry logic"
```

Import documents and keep the bundle fresh:

```bash
okfoo add report.pdf notes.docx data.xlsx
okfoo hook            # post-commit sync, pre-commit validate
okfoo watch           # polling sync
```

Serve it to an agent:

```bash
okfoo mcp --bundle .okf/knowledge
okfoo agent apply     # Cursor / Claude Code / Codex
okfoo dashboard       # http://127.0.0.1:8765
```

## Learn more

- [CLI reference](CLI.md) — every command and flag.
- [Architecture](ARCHITECTURE.md) — modules and data flow.
- [Performance](PERFORMANCE.md) — benchmarks, caches, HNSW decision.
- [Releasing](RELEASING.md) — PyPI trusted publishing.
- [Porting](PORTING.md) — Python vs. Go decision and parity.

## License

MIT. Upstream notices and lineages are in
[`ATTRIBUTION.md`](https://github.com/nachoverdon/okfoo/blob/master/ATTRIBUTION.md)
and `LICENSES/`.
```
