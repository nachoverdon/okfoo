#!/usr/bin/env bash
# Run the test suite with the project virtualenv when available.
set -euo pipefail

PYTHON=python3
if [ -x .venv/bin/python ]; then
  PYTHON=.venv/bin/python
fi

export PYTHONPATH="${PYTHONPATH:+$PYTHONPATH:}src"
exec "$PYTHON" -m pytest -q -p no:warnings
