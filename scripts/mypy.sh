#!/usr/bin/env bash
# Run mypy with the project virtualenv when available.
set -euo pipefail

PYTHON=python3
if [ -x .venv/bin/python ]; then
  PYTHON=.venv/bin/python
fi

exec "$PYTHON" -m mypy src
