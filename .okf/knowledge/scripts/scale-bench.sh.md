---
type: Script
title: scale-bench.sh
description: Script file scripts/scale-bench.sh (shell).
resource: /scripts/scale-bench.sh
tags:
- shell
- script
generated:
  by: okfoo/scanner
  at: '2026-12-10T10:30:59+00:00'
sources:
- id: source
  resource: /scripts/scale-bench.sh
  title: scripts/scale-bench.sh
  last_modified: '2026-12-10T10:30:59+00:00'
x-okfoo-source-hash: 8b0ce257d8b2baab0bf387eef53c6dcb8dab4b943b9ccc4e473c94a3aaf83337
---

# Overview

Auto-generated concept for `scripts/scale-bench.sh`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Script |
| Language | shell |
| Path | `scripts/scale-bench.sh` |
| Bytes | 978 |
| Lines | 39 |

## Content

Excerpt of `scripts/scale-bench.sh` (captured at generation).

```shell
#!/usr/bin/env bash
# Run a scale benchmark against an arbitrary repository.
#
# Usage:
#   scripts/scale-bench.sh /path/to/repo [/tmp/bundle]
#   JOBS=8 RUNS=3 scripts/scale-bench.sh /path/to/repo
#
# The target repository is not modified: the bundle and incremental state live
# under /tmp. The command prints the sync duration and the JSON benchmark.
set -euo pipefail

repo=${1:?usage: scale-bench.sh REPO [BUNDLE]}
bundle=${2:-/tmp/okfoo-scale-bundle}
state=${STATE:-/tmp/okfoo-scale-state.json}
jobs=${JOBS:-0}
runs=${RUNS:-3}

okfoo=okfoo
if [ -x .venv/bin/okfoo ]; then
  okfoo=.venv/bin/okfoo
fi

rm -rf "$bundle" "$state"
echo "repo=$repo bundle=$bundle jobs=$jobs"
start=$SECONDS
"$okfoo" sync \
  --repo "$repo" \
  --output "$bundle" \
  --state "$state" \
  --full --quiet --jobs "$jobs"
echo "sync_seconds=$((SECONDS - start))"

"$okfoo" bench \
  --repo "$repo" \
  --bundle "$bundle" \
  --manifest /nonexistent \
  --runs "$runs" \
  --jobs "$jobs" \
  --json
```
