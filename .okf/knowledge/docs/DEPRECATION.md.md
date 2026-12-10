---
type: Document
title: DEPRECATION.md
description: Document file docs/DEPRECATION.md (markdown).
resource: /docs/DEPRECATION.md
tags:
- markdown
- document
generated:
  by: okfoo/scanner
  at: '2026-12-10T13:38:09+00:00'
sources:
- id: source
  resource: /docs/DEPRECATION.md
  title: docs/DEPRECATION.md
  last_modified: '2026-12-10T13:38:09+00:00'
x-okfoo-source-hash: 1ba70bd9e04d14c9b5a6e3b4beba388fdb01509034cfda785cc5b84ef8437d1e
---

# Overview

Auto-generated concept for `docs/DEPRECATION.md`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Document |
| Language | markdown |
| Path | `docs/DEPRECATION.md` |
| Bytes | 2450 |
| Lines | 72 |

## Content

Excerpt of `docs/DEPRECATION.md` (captured at generation).

```markdown
# Deprecation policy

`okfoo` follows [semantic versioning](https://semver.org/). The stable surface
is defined in the [public API](API.md).

## What counts as a breaking change

- Removing or renaming a stable module, class, function or constant.
- Changing a stable function's required parameters or return shape in an
  incompatible way.
- Removing a CLI command or flag, or changing a flag's meaning.
- Raising `PLUGIN_API_VERSION` in an incompatible way.
- Changing the on-disk bundle format in a way that older readers cannot parse.

Internal modules, private names (`_`-prefixed), diagnostic wording and
human-readable output are not covered.

## Deprecation window

A stable API is deprecated before removal:

1. Emit a `DeprecationWarning` at the call site.
2. Mark the name in `docs/API.md` and add a `Deprecated` changelog entry.
3. Document the replacement and removal release.
4. Keep it working for at least **two minor releases** or **90 days**,
   whichever is longer.
5. Remove it only in the next **major** release.

Security fixes may shorten the window when keeping the old behavior would put
users at risk; the advisory and changelog will say so explicitly.

Before 1.0 the same mechanics apply, but the minimum window may be one minor
release when the changelog states it.

## Plugin API

`okfoo.plugins.PLUGIN_API_VERSION` is versioned independently:

- Additive changes keep the version.
- An incompatible change raises the version and is announced in the changelog.
- The previous plugin API version is supported for at least one minor release
  after the new version ships, unless a security issue requires otherwise.

## Implementing a deprecation

```python
import warnings


def old_helper() -> None:
    warnings.warn(
        "okfoo.old_helper is deprecated since 0.7; use new_helper instead.",
        DeprecationWarning,
        stacklevel=2,
    )
```

Also:

- add `.. deprecated:: 0.7` to the docstring;
- add a `Deprecated` section to `CHANGELOG.md`;
- add a migration note to the [upgrade guide](UPGRADING.md);
- update `docs/API.md` to name the replacement.

Tests should assert the warning with `pytest.warns(DeprecationWarning)` so the
deprecation keeps working until removal.

## Removal

Removal happens in a major release. The changelog lists the removed names and
the upgrade guide shows the replacement. The public API contract test is
updated in the same change so an accidental removal cannot pass CI.
```
