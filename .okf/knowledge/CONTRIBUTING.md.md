---
type: Document
title: CONTRIBUTING.md
description: Document file CONTRIBUTING.md (markdown).
resource: /CONTRIBUTING.md
tags:
- markdown
- document
generated:
  by: okfoo/scanner
  at: '2026-12-09T22:34:08+00:00'
sources:
- id: source
  resource: /CONTRIBUTING.md
  title: CONTRIBUTING.md
  last_modified: '2026-12-09T22:34:08+00:00'
x-okfoo-source-hash: 8126291d257cf29505f934b63a09ce43e24664216b1b808ad0d2352ce7100d80
okf_id: okf_c22c422bffce60e5ff45eace2eb5d0b9
---

# Overview

Auto-generated concept for `CONTRIBUTING.md`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Document |
| Language | markdown |
| Path | `CONTRIBUTING.md` |
| Bytes | 2515 |
| Lines | 75 |

## Content

Excerpt of `CONTRIBUTING.md` (captured at generation).

```markdown
# Contributing

Thanks for helping improve okfoo. This project merges two upstreams, so please
keep changes consistent with the conventions below.

## Development setup

```bash
git clone <repo> okfoo && cd okfoo
uv venv --python 3.12
uv pip install -e '.[dev]'
```

Optional extras:

```bash
uv pip install -e '.[docs]'       # PDF/DOCX/XLSX/PPTX/HTML import
uv pip install -e '.[semantic]'   # sentence-transformers embeddings
```

## Checks

All four must pass before a pull request:

```bash
uv run ruff format --check src tests
uv run ruff check src tests
uv run mypy src
uv run pytest
```

`pre-commit install` wires ruff, mypy and pytest into Git.

## Design rules

- **The engine is deterministic.** No LLM calls in the validator, parser,
  generator or search core.
- **The v0.3 core is authoritative.** `src/okfoo/validate.py`,
  `scanner.py`, `manifest.py`, `audit.py`, `cohesion.py`, `index.py` and
  `vault.py` are adapted from okflint (MIT). Prefer minimal, reviewable
  changes there and keep the adapted upstream tests green.
- **Spec model first.** Put v0.3 semantics in `spec.py`, not in ad-hoc
  helpers spread across commands.
- **Never lose unknown data.** Parsing/serializing a concept must preserve
  unknown keys and key order (OKF v0.3 §4).
- **Write atomically.** Use the existing temp-file + replace helpers.
- **Typed and documented.** Public functions get Google-style docstrings and
  type hints; the package ships `py.typed`.
- **Generated files are marked.** Anything okfoo writes carries
  `generated.by: okfoo/<component>` so `prune` can remove it safely.

## Adding a CLI command

1. Implement the logic in a module, not in `cli.py`.
2. Add a `_cmd_<name>` handler in `cli.py`.
3. Register an argparse subparser with `set_defaults(func=...)`.
4. Add tests under `tests/` and document the command in `README.md`.
5. Update `CHANGELOG.md`.

## Upstream test suite

`tests/upstream/` is adapted from okflint with only the package rename. Do not
weaken those assertions to make a local change pass; fix the implementation or
explain the intentional divergence in a new test.

## Licensing

By contributing you agree your work is licensed under the project's MIT
license.

- Keep `ATTRIBUTION.md` accurate when reusing upstream code.
- Put required attribution in `NOTICE` and full license texts in `LICENSES/`.
- Do **not** add GPL, LGPL, AGPL, SSPL or other copyleft source without an
  explicit project decision; the current dependency and source set is
  MIT/BSD/Apache-2.0 only.
```
