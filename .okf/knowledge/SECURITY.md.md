---
type: Document
title: SECURITY.md
description: Document file SECURITY.md (markdown).
resource: /SECURITY.md
tags:
- markdown
- document
generated:
  by: okfoo/scanner
  at: '2026-12-10T14:55:14+00:00'
sources:
- id: source
  resource: /SECURITY.md
  title: SECURITY.md
  last_modified: '2026-12-10T14:55:14+00:00'
x-okfoo-source-hash: 9268b114e975a9bf1e997df4763c118f42ceb365229dc42f27f5d383d4f33830
---

# Overview

Auto-generated concept for `SECURITY.md`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Document |
| Language | markdown |
| Path | `SECURITY.md` |
| Bytes | 2588 |
| Lines | 66 |

## Content

Excerpt of `SECURITY.md` (captured at generation).

```markdown
# Security policy

## Supported versions

| Version | Supported |
| --- | --- |
| 1.1.x | ✅ |
| 1.0.x | security fixes |
| < 1.0 | best effort |

The latest minor release receives fixes and security updates; the previous
minor receives security fixes for at least 90 days. See the
[upgrade guide](docs/UPGRADING.md).

## Reporting a vulnerability

Please **do not open a public issue** for a security problem.

Use GitHub's private vulnerability reporting:

<https://github.com/nachoverdon/okfoo/security/advisories/new>

Include the affected version, a reproduction, and the impact. We aim to
acknowledge reports within a few days and to publish a fix and advisory once a
patch is available.

## Scope

In scope:

- the `okfoo` CLI and library;
- the MCP stdio, HTTP and SSE transports;
- the dashboard;
- importers (local files and URL import);
- the plugin loader and agent configuration writers.

## Security-relevant behavior

- **HTTP MCP** binds to `127.0.0.1` by default. Non-loopback binds require a
  bearer token (`--token` or `OKFOO_MCP_TOKEN`) unless
  `--allow-unauthenticated` is explicitly set. Browser origins are restricted
  to localhost unless `--allow-origin` is used.
- **URL import** blocks private, loopback, link-local and reserved addresses by
  default, re-validates redirects, caps responses at 32 MiB and times out after
  30 seconds. Use `--allow-private` only for trusted internal networks.
- **Plugins** run in-process with normal Python permissions. Install only
  plugins you trust. Plugin failures are isolated and reported by
  `okfoo doctor`, but a plugin can still affect its own importers, embedders or
  tools.
- **Generated bundles** contain excerpts of repository files and extracted
  documentation. Treat a committed `.okf/knowledge` bundle as you would the
  source repository itself; do not generate it over secrets or credentials.
- **Caches** (`.okfoo/`, `.okf/knowledge/.okfoo/`) are local and content-keyed.
  They are not encrypted.
- `okfoo` has no telemetry and makes no network calls except the optional model
  download for ONNX/sentence-transformers embeddings and explicit URL imports.

## Dependency and supply-chain posture

- Runtime dependencies are MIT/BSD/Apache-2.0.
- Calibre is an optional external GPL-3.0 process for MOBI/AZW input and is not
  bundled or linked.
- `uv.lock` pins the development environment; releases use PyPI trusted
  publishing (OIDC) with no long-lived API token.
- The `SBOM` workflow publishes an SPDX JSON artifact for each release.
- Dependabot tracks pip, Docker and GitHub Actions updates.
```
