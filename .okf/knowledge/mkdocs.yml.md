---
type: Configuration
title: mkdocs.yml
description: Configuration file mkdocs.yml (yaml).
resource: /mkdocs.yml
tags:
- yaml
- configuration
generated:
  by: okfoo/scanner
  at: '2026-12-10T00:19:12+00:00'
sources:
- id: source
  resource: /mkdocs.yml
  title: mkdocs.yml
  last_modified: '2026-12-10T00:19:12+00:00'
x-okfoo-source-hash: efd2ca90fc4f30eb7c3ab3b2aa36e7c5bf85219efead9b987b9dd1cb2b6fc811
---

# Overview

Auto-generated concept for `mkdocs.yml`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Configuration |
| Language | yaml |
| Path | `mkdocs.yml` |
| Bytes | 1034 |
| Lines | 49 |

## Content

Excerpt of `mkdocs.yml` (captured at generation).

```yaml
site_name: okfoo
site_description: OKF v0.3 knowledge base generator, validator and search for Python.
site_url: https://nachoverdon.github.io/okfoo/
repo_url: https://github.com/nachoverdon/okfoo
repo_name: nachoverdon/okfoo
edit_uri: edit/master/docs/

docs_dir: docs
site_dir: site

theme:
  name: material
  palette:
    - scheme: default
      primary: teal
      toggle:
        icon: material/weather-night
        name: Switch to dark mode
    - scheme: slate
      primary: teal
      toggle:
        icon: material/weather-sunny
        name: Switch to light mode
  features:
    - navigation.sections
    - navigation.top
    - content.code.copy
    - search.highlight
    - search.suggest

nav:
  - Home: index.md
  - CLI: CLI.md
  - Architecture: ARCHITECTURE.md
  - Performance: PERFORMANCE.md
  - Releasing: RELEASING.md
  - Porting: PORTING.md

markdown_extensions:
  - admonition
  - tables
  - toc:
      permalink: true
  - pymdownx.highlight
  - pymdownx.superfences
  - pymdownx.inlinehilite

plugins:
  - search
```
