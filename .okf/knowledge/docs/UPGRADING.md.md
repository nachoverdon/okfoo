---
type: Document
title: UPGRADING.md
description: Document file docs/UPGRADING.md (markdown).
resource: /docs/UPGRADING.md
tags:
- markdown
- document
generated:
  by: okfoo/scanner
  at: '2026-12-10T14:55:14+00:00'
sources:
- id: source
  resource: /docs/UPGRADING.md
  title: docs/UPGRADING.md
  last_modified: '2026-12-10T14:55:14+00:00'
x-okfoo-source-hash: f4b401cd6e61e040d228c06d688a6e56ea7f32549b038614066c2d6697b0a5b1
---

# Overview

Auto-generated concept for `docs/UPGRADING.md`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Document |
| Language | markdown |
| Path | `docs/UPGRADING.md` |
| Bytes | 4764 |
| Lines | 123 |

## Content

Excerpt of `docs/UPGRADING.md` (captured at generation).

```markdown
# Upgrading okfoo

`okfoo` follows semantic versioning. This guide covers the supported upgrade
path, the 1.0 compatibility promise and the changes that may need action.

## Support policy

- The **latest minor release** receives fixes and security updates.
- The **previous minor release** receives security fixes for at least 90 days.
- Older releases are best effort; upgrade before reporting a non-security bug.
- Pre-1.0 releases may change internal modules between minors. Starting with
  **1.0.0**, the [public API](API.md) is frozen and follows the
  [deprecation policy](DEPRECATION.md).

## Upgrade checklist

```bash
# upgrade the tool
uv tool upgrade okfoo
# or: python -m pip install --upgrade okfoo

# verify the new version and the environment
okfoo --version
okfoo doctor

# refresh generated material
okfoo validate --strict --manifest okf-base.yaml
okfoo sync --full --jobs 4
okfoo index --manifest okf-base.yaml --apply
okfoo validate --strict --manifest okf-base.yaml
```

If you commit `.okf/knowledge`, review the regenerated diff before committing.
If you use a vector index, rebuild it after an embedding-model or index-format
change:

```bash
okfoo vector rebuild
```

## Upgrading to 1.0

1.0 freezes the stable library names in [API.md](API.md) and keeps plugin API
version `1`.

Action required: none for normal CLI/bundle use. Notes:

- **Manifest types** — if you use `okfoo sync --api-concepts`, the manifest
  must declare the `API` type. Manifests created by `okfoo init` since 0.6
  already do; add the type to older manifests.
- **Coverage gate** — development environments need `pytest-cov` and
  `hypothesis` (`.[dev]`) to run the full check suite.
- **MCP** — the legacy `2024-11-05` and modern `2026-07-28` eras remain
  supported. Existing client configs do not need changes.
- **Docs site** — deployed from `master`; the Roadmap page carries the current
  release marker.

## Upgrading from 1.0 to 1.1

No stable library API changed. Sync behavior is safer by default:

- **Gitignore is honored** in Git work trees. If a workflow depended on
  scanning ignored untracked files, pass `--no-gitignore` or an explicit
  `--include PATH`.
- **Additional filters** are available through repeatable `--exclude` and
  `--include` flags and through `base.roots[].exclude_patterns` in
  `okf-base.yaml`.
- **Binary files** with a NUL byte in the first 8 KiB are skipped. Use
  `--verbose` to see what was skipped.
- **Agent skills** now carry YAML frontmatter. Re-run `okfoo agent apply` to
  update Claude Code's skill and to add
  `.agents/skills/okfoo/SKILL.md` for Antigravity.

## Upgrading from 0.5 to 0.6

- `okfoo sync --api-concepts` can emit per-symbol `API` concepts. It is
  opt-in; existing bundles and search results are unchanged unless enabled.
- The generated `API` concepts require the `API` type in `okf-base.yaml`.
  Re-run `okfoo init --force` only in a scratch directory, or copy the type
  block from a fresh manifest.
- API concepts are pruned when the flag is removed or a symbol disappears.

## Upgrading from 0.4 to 0.5

- MCP over HTTP is available with `okfoo mcp --http`; stdio remains the
  default. Non-loopback binds require a bearer token.
- `okfoo mcp --bundle [NAME=]DIR` serves multiple bundles; tools accept an
  optional `bundle` argument.
- Agent configuration now covers Antigravity (`.agents/mcp_config.json`) and
  OpenCode (`opencode.json`) in addition to Cursor, Claude Code and Codex.
- The dashboard exposes `/health` and `/metrics`; containers have a
  `HEALTHCHECK`.

## Upgrading from 0.3 to 0.4

- Optional ONNX MiniLM embeddings: install `okfoo[onnx]`; `auto` prefers ONNX
  when available and falls back to sentence-transformers or hashing.
- URL import (`okfoo add --url`) blocks private, loopback and reserved
  addresses by default; use `--allow-private` only on trusted networks.
- PDF/DOCX/XLSX/PPTX, EPUB, IPYNB, MOBI/AZW/AZW3 import is available through
  extras or Calibre's external `ebook-convert`.
- The plugin API (importers, embedders, MCP tools) is version `1`.

## Package and index changes

- A new embedding model or vector index format requires
  `okfoo vector rebuild`; `okfoo vector status` names the reason.
- The BM25 and validation caches are content-keyed and safe to delete
  (`.okfoo/` and `.okf/knowledge/.okfoo/`).
- `okfoo identity ensure --apply` may report that a vector rebuild is needed.

## Rolling back

Reinstall the previous version and restore the bundle from Git if the new
generator produced changes you do not want:

```bash
uv tool install 'okfoo==0.6.1'
git restore .okf/knowledge
```

Generated files carry `generated.by: okfoo/*`, so `okfoo prune` can clean up
orphans after a rollback without touching author-owned concepts.
```
