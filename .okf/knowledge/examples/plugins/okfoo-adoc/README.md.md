---
type: Document
title: README.md
description: Document file examples/plugins/okfoo-adoc/README.md (markdown).
resource: /examples/plugins/okfoo-adoc/README.md
tags:
- markdown
- document
generated:
  by: okfoo/scanner
  at: '2026-12-10T10:41:19+00:00'
sources:
- id: source
  resource: /examples/plugins/okfoo-adoc/README.md
  title: examples/plugins/okfoo-adoc/README.md
  last_modified: '2026-12-10T10:41:19+00:00'
x-okfoo-source-hash: fe5802b8c59aa10eee5130d631060f341bc9b2bf484199b774fad85c48c22c99
---

# Overview

Auto-generated concept for `examples/plugins/okfoo-adoc/README.md`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Document |
| Language | markdown |
| Path | `examples/plugins/okfoo-adoc/README.md` |
| Bytes | 321 |
| Lines | 11 |

## Content

Excerpt of `examples/plugins/okfoo-adoc/README.md` (captured at generation).

```markdown
# okfoo-adoc (example plugin)

Registers an AsciiDoc importer and an 8-dimension hashing embedder.

```bash
pip install -e examples/plugins/okfoo-adoc
okfoo add chapter.adoc
okfoo vector index --embedder hash-8   # if you want the example embedder
```

The plugin is loaded through the `okfoo.plugins` entry-point group.
```
