#!/usr/bin/env bash
# Validate this repository's own OKF bundle. Used by pre-commit and CI.
set -euo pipefail

PYTHON=python3
if [ -x .venv/bin/python ]; then
  PYTHON=.venv/bin/python
fi

export PYTHONPATH="${PYTHONPATH:+$PYTHONPATH:}src"
exec "$PYTHON" -m okfoo validate --strict --manifest okf-base.yaml
