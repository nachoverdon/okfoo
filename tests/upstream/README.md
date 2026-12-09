# Upstream test suite (adapted from okflint)

These tests are adapted from [`okflint`](https://github.com/mattdav/okflint)
(MIT, fork `bramtenhove/okflint` branch `feat/okf-0.3`). Only the package name
was changed (`okflint` → `okfoo`); the fixtures and assertions are otherwise
upstream.

They are vendored to pin the v0.3 validator, scanner, manifest, audit, cohesion,
index and vault semantics against the original test suite. `test_cli.py` was
omitted because `okfoo` ships a different unified CLI; CLI behavior is covered
by `tests/test_cli.py` and `tests/test_agent_dashboard.py`.

Run them with:

```bash
pytest tests/upstream
```
