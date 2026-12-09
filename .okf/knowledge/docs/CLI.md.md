---
type: Document
title: CLI.md
description: Document file docs/CLI.md (markdown).
resource: /docs/CLI.md
tags:
- markdown
- document
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:04:23+00:00'
sources:
- id: source
  resource: /docs/CLI.md
  title: docs/CLI.md
  last_modified: '2026-12-09T22:04:23+00:00'
x-okfoo-source-hash: 12cce0931f2d1daccad2946d015d065b149c610bbe72512fe788a339df89b273
okf_id: okf_c1633635de02f84bb7e59abd93f7fa4d
---

# Overview

Auto-generated concept for `docs/CLI.md`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Document |
| Language | markdown |
| Path | `docs/CLI.md` |
| Bytes | 9167 |
| Lines | 336 |

## Content

Excerpt of `docs/CLI.md` (captured at generation).

```markdown
# CLI reference

`okfoo --help` lists every command. Global: `--version`.

All commands that read a bundle accept `--bundle` (default
`.okf/knowledge`). Most commands that touch the repository accept `--repo`
(default `.`). Relative paths resolve against the current directory.

---

## Setup

### `okfoo init`

Create `.okf/knowledge`, a v0.3 `okf-base.yaml` and a root `index.md`.

| Option | Description |
| --- | --- |
| `--dir DIR` | Target repository (default `.`). |
| `--force` | Overwrite an existing manifest. |

```bash
okfoo init
```

### `okfoo sync` / `okfoo scan`

Generate or update concepts from the Git tree.

| Option | Description |
| --- | --- |
| `--repo DIR` | Repository (default `.`). |
| `--output DIR` | Bundle output (default `.okf/knowledge`). |
| `--full` | Ignore incremental state and rescan everything. |
| `--dry-run` | Report changes without writing. |
| `--quiet` | Suppress the summary. |
| `--max-files N` | Cap emitted files (default 5000). |
| `--max-bytes N` | Per-file size cap (default 1,000,000). |

### `okfoo watch`

Poll the working tree and sync on change.

| Option | Description |
| --- | --- |
| `--repo DIR` | Repository (default `.`). |
| `--output DIR` | Bundle output. |
| `--interval SEC` | Poll interval (default 1.0). |
| `--once` | Run a single cycle and exit (CI-friendly). |
| `--quiet` | Suppress per-cycle output. |

### `okfoo add FILES...`

Import PDF, DOCX, XLSX, PPTX, HTML, CSV, TXT or Markdown.

| Option | Description |
| --- | --- |
| `--repo DIR` | Repository root for bundle-relative paths. |
| `--output DIR` | Bundle output. |
| `--dry-run` | Convert and report without writing. |

Requires `okfoo[docs]` for PDF/DOCX/XLSX/PPTX/HTML (HTML has a plain-text
fallback). Long documents also emit `__cN` derived chunk concepts.

### `okfoo prune`

Remove generated concepts whose source file disappeared. Only files with
`generated.by: okfoo/*` are candidates.

| Option | Description |
| --- | --- |
| `--repo DIR` | Repository root. |
| `--output DIR` | Bundle output. |
| `--dry-run` | List without deleting. |

### `okfoo hook`

Install or remove a Git hook.

| Option | Description |
| --- | --- |
| `--repo DIR` | Repository root. |
| `--type post-commit\|pre-commit` | `post-commit` syncs; `pre-commit` validates. |
| `--uninstall` | Remove an okfoo-owned hook. |

---

## Validation and audit

### `okfoo validate` (alias `lint`)

Normative v0.3 conformance gate. Exit 0 if conformant, 1 otherwise, 2 on
manifest/configuration error.

| Option | Description |
| --- | --- |
| `--manifest FILE` | Manifest (default `okf-base.yaml`). |
| `--vault FILE` | `okf-vault.json` for multi-bundle mode. |
| `--json` | Machine-readable diagnostics. |
| `--strict` | Treat warnings as failure. |
| `TARGETS...` | Files or directories (default: manifest roots). |

```bash
okfoo validate --manifest okf-base.yaml
okfoo validate --strict --json
```

### `okfoo validate-manifest FILE`

Validate a manifest's structure alone, without scanning a base. Exit 0 valid,
2 invalid. `--json` for machine output.

### `okfoo audit`

Descriptive inventory (statistics, broken links, split candidates). Always
exits 0.

| Option | Description |
| --- | --- |
| `--manifest FILE` | Manifest to audit. |
```
