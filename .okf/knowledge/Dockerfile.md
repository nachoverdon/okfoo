---
type: File
title: Dockerfile
description: File file Dockerfile (unknown).
resource: /Dockerfile
tags:
- unknown
- file
generated:
  by: okfoo/scanner
  at: '2026-12-10T10:44:32+00:00'
sources:
- id: source
  resource: /Dockerfile
  title: Dockerfile
  last_modified: '2026-12-10T10:44:32+00:00'
x-okfoo-source-hash: 50418d6bbd4d2695540e457e8370891c15c22b88ea1525147c7333883f60a1b8
---

# Overview

Auto-generated concept for `Dockerfile`.

## Metadata

| Field | Value |
| --- | --- |
| Type | File |
| Language | unknown |
| Path | `Dockerfile` |
| Bytes | 526 |
| Lines | 22 |

## Content

Excerpt of `Dockerfile` (captured at generation).

```
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Build metadata needed by pyproject.toml and the wheel license set.
COPY pyproject.toml README.md LICENSE NOTICE ATTRIBUTION.md /app/
COPY LICENSES /app/LICENSES
COPY src /app/src

RUN pip install --no-cache-dir .

RUN useradd --create-home --uid 10001 okfoo \
    && chown -R okfoo:okfoo /app
USER okfoo

EXPOSE 8765
ENTRYPOINT ["okfoo"]
CMD ["dashboard", "--host", "0.0.0.0", "--port", "8765"]
```
