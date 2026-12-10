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
