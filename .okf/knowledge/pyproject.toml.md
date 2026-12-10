---
type: Configuration
title: pyproject.toml
description: Configuration file pyproject.toml (toml).
resource: /pyproject.toml
tags:
- toml
- configuration
generated:
  by: okfoo/scanner
  at: '2026-12-10T16:11:25+00:00'
sources:
- id: source
  resource: /pyproject.toml
  title: pyproject.toml
  last_modified: '2026-12-10T16:11:25+00:00'
x-okfoo-source-hash: ec9c4ae76c7b3d2575aa43cf40564c790c9d60602f96e4e11e5c4058deaaf93e
okf_id: okf_d9649bd6444a64bfd4755b3837069f49
---

# Overview

Auto-generated concept for `pyproject.toml`.

## Metadata

| Field | Value |
| --- | --- |
| Type | Configuration |
| Language | toml |
| Path | `pyproject.toml` |
| Bytes | 3026 |
| Lines | 143 |

## Content

Excerpt of `pyproject.toml` (captured at generation).

```toml
[build-system]
requires = ["hatchling >= 1.26"]
build-backend = "hatchling.build"

[project]
name = "okfoo"
version = "1.1.0"
description = "OKF v0.3 knowledge base generator, validator and search for Python."
readme = "README.md"
license = "MIT"
license-files = ["LICENSE", "NOTICE", "ATTRIBUTION.md", "LICENSES/*"]
requires-python = ">=3.12"
authors = [
  {name = "Nacho Verdon", email = "nverblaz@gmail.com"},
]
maintainers = [
  {name = "Nacho Verdon", email = "nverblaz@gmail.com"},
]
keywords = [
  "okf",
  "open-knowledge-format",
  "knowledge-base",
  "generator",
  "linter",
  "validation",
  "search",
  "mcp",
]
classifiers = [
  "Development Status :: 5 - Production/Stable",
  "Intended Audience :: Developers",
  "License :: OSI Approved :: MIT License",
  "Operating System :: OS Independent",
  "Programming Language :: Python :: 3",
  "Programming Language :: Python :: 3.12",
  "Programming Language :: Python :: 3.13",
  "Topic :: Documentation",
  "Topic :: Software Development :: Quality Assurance",
  "Topic :: Text Processing :: Markup :: Markdown",
  "Typing :: Typed",
]
dependencies = [
  "beartype>=0.22.9",
  "pyyaml>=6.0.3",
]

[project.scripts]
okfoo = "okfoo.cli:main"

[project.urls]
Homepage = "https://github.com/nachoverdon/okfoo"
Repository = "https://github.com/nachoverdon/okfoo"
Issues = "https://github.com/nachoverdon/okfoo/issues"
Changelog = "https://github.com/nachoverdon/okfoo/blob/master/CHANGELOG.md"
Documentation = "https://github.com/nachoverdon/okfoo/blob/master/docs/CLI.md"

[project.optional-dependencies]
docs = [
  "pypdf>=5.0",
  "python-docx>=1.1",
  "openpyxl>=3.1",
  "python-pptx>=0.6",
  "markdownify>=0.13",
]
semantic = [
  "numpy>=1.26",
  "sentence-transformers>=3.0",
]
onnx = [
  "numpy>=1.26",
  "onnxruntime>=1.18",
  "tokenizers>=0.15",
  "huggingface-hub>=0.23",
]
site = [
  "mkdocs-material>=9.5",
]
dev = [
  "pytest>=8.0",
  "pytest-cov>=7.0",
  "hypothesis>=6.100",
  "ruff>=0.6",
  "mypy>=1.11",
  "types-PyYAML>=6.0",
  "pre-commit>=4.0",
  "numpy>=1.26",
  "build>=1.2",
  "diff-cover>=9.0",
  "pip-audit>=2.8",
  "zizmor>=1.5",
]

[tool.ruff]
target-version = "py312"
line-length = 88
indent-width = 4

[tool.ruff.lint]
select = ["E", "W", "F", "I", "B", "C4", "UP"]
ignore = ["E501"]

[tool.ruff.format]
quote-style = "double"
indent-style = "space"
line-ending = "auto"

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]
addopts = "-q --strict-config --strict-markers"

[tool.coverage.run]
source = ["okfoo"]
branch = true

[tool.coverage.report]
show_missing = true
fail_under = 85

[tool.mypy]
python_version = "3.12"
strict = false
warn_unused_ignores = false
ignore_missing_imports = true

[tool.hatch.build.targets.wheel]
packages = ["src/okfoo"]

[tool.hatch.build.targets.wheel.force-include]
"src/okfoo/py.typed" = "okfoo/py.typed"

[tool.hatch.build.targets.sdist]
exclude = [
  "/.okf",
  "/.okfoo",
  "/.github",
  "/.ignored",
  "/.venv",
  "/dist",
  "/.pytest_cache",
  "/.mypy_cache",
  "/.ruff_cache",
]
```
