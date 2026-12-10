---
type: Document
title: RELEASING.md
description: Document file docs/RELEASING.md (markdown).
resource: /docs/RELEASING.md
tags:
- markdown
- document
generated:
  by: okfoo/scanner
  at: '2026-12-10T16:11:25+00:00'
sources:
- id: source
  resource: /docs/RELEASING.md
  title: docs/RELEASING.md
  last_modified: '2026-12-10T16:11:25+00:00'
x-okfoo-source-hash: 7696a23b31ad8a4b9c34cc593bdf2de56798d0b4fec2938ab1cde1f4b5020454
---

# Overview

Auto-generated concept for `docs/RELEASING.md`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Document |
| Language | markdown |
| Path | `docs/RELEASING.md` |
| Bytes | 3221 |
| Lines | 96 |

## Content

Excerpt of `docs/RELEASING.md` (captured at generation).

```markdown
# Releasing

Releases are published by `.github/workflows/release.yml` when a `v*` tag is
pushed. The workflow builds the sdist and wheel, checks the metadata, publishes
to PyPI with **trusted publishing** (OIDC, no API token), and creates a GitHub
release with the artifacts.

## Cadence and support

- **Patch** releases carry fixes and documentation corrections.
- **Minor** releases add features and non-breaking API additions.
- **Major** releases may remove deprecated names, following the
  [deprecation policy](DEPRECATION.md).
- There is no fixed calendar: releases ship when the changelog and gates are
  ready. Security fixes may ship out of band.
- The latest minor is fully supported; the previous minor receives security
  fixes for at least 90 days. See the [upgrade guide](UPGRADING.md).

The [public API](API.md) is frozen at 1.0. Any change to a stable name must
update `tests/data/public_api.json` and `docs/API.md` in the same pull request.

## One-time PyPI setup

PyPI project: <https://pypi.org/project/okfoo/>

Configure a trusted publisher at
<https://pypi.org/manage/project/okfoo/settings/publishing/> with:

| Field | Value |
| --- | --- |
| Owner | `nachoverdon` |
| Repository | `okfoo` |
| Workflow name | `release.yml` |
| Environment | `pypi` |

Recommended: create a `pypi` environment in the GitHub repository settings
(Settings → Environments) so the publish job is gated and auditable.

No `PYPI_API_TOKEN` secret is required.

## Release checklist

1. Update the version in both places:
   - `pyproject.toml` → `version`
   - `src/okfoo/__init__.py` → `__version__`
2. Move the `CHANGELOG.md` entry from “Unreleased” to the release date.
3. Run the full checks:
   ```bash
   uv run ruff check src tests
   uv run mypy src
   uv run pytest --cov=okfoo --cov-branch --cov-report=term-missing --cov-fail-under=85
   okfoo validate --strict --manifest okf-base.yaml
   okfoo bench --runs 1 --budget benchmarks/budgets.json
   ```
4. Build and check the package:
   ```bash
   uv build
   uvx twine check dist/*
   ```
5. Commit, tag, and push:
   ```bash
   git add -A
   git commit -m "chore: release v0.1.0"
   git tag -a v0.1.0 -m "okfoo v0.1.0"
   git push origin master --tags
   ```
6. Watch the `Release` workflow. It publishes `okfoo==0.1.0` to PyPI and
   creates the GitHub release. The `Docs` workflow deploys the MkDocs site on
   every push to `master`; because the release commit lands there first, verify
   the version marker on the Roadmap page after the release.
7. Verify:
   ```bash
   pip index versions okfoo
   gh release view v0.1.0
   ```

## Local dry run

```bash
uv build
uvx twine check dist/*
python -m venv /tmp/okfoo-release
/tmp/okfoo-release/bin/pip install dist/okfoo-0.1.0-py3-none-any.whl
/tmp/okfoo-release/bin/okfoo --version
```

## License artifacts

The wheel and sdist include `LICENSE`, `NOTICE`, `ATTRIBUTION.md` and
`LICENSES/` (Apache-2.0 and okflint MIT). `twine check` verifies the long
description; verify the license files are present with:

```bash
unzip -l dist/okfoo-0.1.0-py3-none-any.whl | grep -E 'LICENSE|NOTICE|ATTRIBUTION|LICENSES'
tar tzf dist/okfoo-0.1.0.tar.gz | grep -E 'LICENSE|NOTICE|ATTRIBUTION|LICENSES'
```
```
