---
type: Source
title: test_docs.py
description: Source file tests/test_docs.py (python).
resource: /tests/test_docs.py
tags:
- python
- source
generated:
  by: okfoo/scanner
  at: '2026-12-10T13:36:24+00:00'
sources:
- id: source
  resource: /tests/test_docs.py
  title: tests/test_docs.py
  last_modified: '2026-12-10T13:36:24+00:00'
x-okfoo-source-hash: bdeb2a94c8cc35078594ecd7c3fb660679832f0a6ba99ece5d47a9c6fcb05da3
---

# Overview

Auto-generated concept for `tests/test_docs.py`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Source |
| Language | python |
| Path | `tests/test_docs.py` |
| Bytes | 2834 |
| Lines | 86 |

## Symbols

| Kind | Name | Line |
| --- | --- | --- |
| function | `_local_targets` | 23 |
| function | `test_markdown_links_resolve` | 36 |
| function | `_nav_files` | 46 |
| function | `test_nav_entries_exist` | 64 |
| function | `test_every_docs_page_is_in_the_nav` | 69 |
| function | `test_cli_commands_are_documented` | 77 |

## API Documentation

````text
[module] test_docs

Documentation audit: links, navigation and CLI coverage.
````

## Content

Excerpt of `tests/test_docs.py` (captured at generation).

```python
"""Documentation audit: links, navigation and CLI coverage."""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote

import yaml

from okfoo.cli import build_parser

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
ROOT_MARKDOWN = [
    ROOT / name
    for name in ("README.md", "CONTRIBUTING.md", "SECURITY.md", "ATTRIBUTION.md")
]
FENCED_CODE = re.compile(r"```.*?```", re.DOTALL)
LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")


def _local_targets(path: Path) -> list[str]:
    text = FENCED_CODE.sub("", path.read_text(encoding="utf-8"))
    targets: list[str] = []
    for raw in LINK.findall(text):
        target = raw.strip().split()[0].strip("<>")
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target = unquote(target.split("#", 1)[0])
        if target:
            targets.append(target)
    return targets


def test_markdown_links_resolve() -> None:
    failures: list[str] = []
    for path in sorted(DOCS.glob("*.md")) + ROOT_MARKDOWN:
        for target in _local_targets(path):
            resolved = (path.parent / target).resolve()
            if not resolved.exists():
                failures.append(f"{path.relative_to(ROOT)} -> {target}")
    assert not failures, "Broken local links:\n" + "\n".join(failures)


def _nav_files() -> list[Path]:
    config = yaml.safe_load((ROOT / "mkdocs.yml").read_text(encoding="utf-8"))
    found: list[Path] = []

    def walk(value: object) -> None:
        if isinstance(value, dict):
            for child in value.values():
                walk(child)
        elif isinstance(value, list):
            for child in value:
                walk(child)
        elif isinstance(value, str) and not value.startswith(("http://", "https://")):
            found.append(DOCS / value)

    walk(config["nav"])
    return found


def test_nav_entries_exist() -> None:
    missing = [path for path in _nav_files() if not path.exists()]
    assert not missing, f"mkdocs nav points at missing files: {missing}"


def test_every_docs_page_is_in_the_nav() -> None:
    nav = {path.resolve() for path in _nav_files()}
    missing = sorted(
        path.name for path in DOCS.glob("*.md") if path.resolve() not in nav
    )
    assert not missing, f"docs pages missing from mkdocs nav: {missing}"


def test_cli_commands_are_documented() -> None:
    parser = build_parser()
    subparsers = next(action for action in parser._actions if action.dest == "command")
    cli_docs = (DOCS / "CLI.md").read_text(encoding="utf-8")
    missing = sorted(
        command
        for command in subparsers.choices
        if f"okfoo {command}" not in cli_docs and f"`{command}`" not in cli_docs
    )
    assert not missing, f"CLI commands missing from docs/CLI.md: {missing}"
```
