---
type: Document
title: COMPATIBILITY.md
description: Document file docs/COMPATIBILITY.md (markdown).
resource: /docs/COMPATIBILITY.md
tags:
- markdown
- document
generated:
  by: okfoo/scanner
  at: '2026-12-10T14:52:59+00:00'
sources:
- id: source
  resource: /docs/COMPATIBILITY.md
  title: docs/COMPATIBILITY.md
  last_modified: '2026-12-10T14:52:59+00:00'
x-okfoo-source-hash: 83364c311b7c20f624a4397edb1b765af03a417c33c80cbe2830644609579fe2
---

# Overview

Auto-generated concept for `docs/COMPATIBILITY.md`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Document |
| Language | markdown |
| Path | `docs/COMPATIBILITY.md` |
| Bytes | 3068 |
| Lines | 73 |

## Content

Excerpt of `docs/COMPATIBILITY.md` (captured at generation).

```markdown
# Client compatibility

`okfoo agent apply` writes project-local MCP configuration for the clients
below. All use the same stdio command:

```bash
okfoo mcp --bundle .okf/knowledge
```

| Client | Project config | Shape | Agent support |
| --- | --- | --- | --- |
| Cursor | `.cursor/mcp.json` | `mcpServers.okfoo` (JSON) | `agent apply --client cursor` |
| Claude Code | `.mcp.json` + `.claude/skills/okfoo/SKILL.md` | `mcpServers.okfoo` (JSON) + Agent Skill | `agent apply --client claude` |
| Codex | `.codex/config.toml` + `AGENTS.md` | `[mcp_servers.okfoo]` (TOML) | `agent apply --client codex` |
| Antigravity | `.agents/mcp_config.json` + `.agents/skills/okfoo/SKILL.md` | `mcpServers.okfoo` (JSON) + Agent Skill | `agent apply --client antigravity` |
| OpenCode | `opencode.json` | `mcp.okfoo` (local command array) | `agent apply --client opencode` |

Use `--client all` (default) to write every adapter. `plan` is read-only,
`apply` is idempotent, and unowned/conflicting files are reported rather than
overwritten.

## Protocol eras

The server supports both eras; the client decides which one it uses:

- **Legacy `2024-11-05`** — `initialize`, tools, resources, prompts, ping.
- **Modern `2026-07-28`** — stateless `_meta` requests, `server/discover`,
  tools, resources, Skills.

Clients that do not send modern `_meta` keep working through the legacy era.
Modern clients get the modern envelope. A process selects one era on its first
request; mixed-era requests are rejected explicitly.

## Status

| Client | Config adapter | Protocol-level coverage | Real-client smoke test |
| --- | --- | --- | --- |
| Cursor | ✅ | legacy + modern | manual |
| Claude Code | ✅ | legacy + modern | manual |
| Codex | ✅ | legacy + modern | manual |
| Antigravity | ✅ | legacy + modern | manual |
| OpenCode | ✅ | legacy + modern | manual |

Automated tests cover the configuration writers, conflict/ownership behavior,
and the MCP protocol eras. Real-client smoke tests depend on each client's
installed version and are tracked in Stage 5.1.

## Antigravity notes

Antigravity 2.x uses a workspace file at `.agents/mcp_config.json` (or the
global `~/.gemini/config/mcp_config.json`). The workspace adapter writes the
`mcpServers` map and preserves other keys. It also installs the project skill
at `.agents/skills/okfoo/SKILL.md`, with Agent Skills YAML frontmatter
(`name`, `description`) on line 1 and the ownership marker after it.

## OpenCode notes

OpenCode reads `opencode.json`/`opencode.jsonc`; the adapter writes a local
server entry under `mcp.okfoo` with `type: "local"` and a command array. If an
existing file uses the newer `mcp.servers` shape, the adapter updates that map
instead. OpenCode's JSON parser accepts comments, but the adapter writes plain
JSON to keep merging deterministic.

## Manual verification

```bash
okfoo agent plan
okfoo agent apply
# restart the client, then ask it to call okfoo_status
```

If a client reports a schema error, run `okfoo agent remove --client <name>` and
file an issue with the client version.
```
