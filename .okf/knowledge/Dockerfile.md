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
  at: '2026-12-10T11:52:38+00:00'
sources:
- id: source
  resource: /Dockerfile
  title: Dockerfile
  last_modified: '2026-12-10T11:52:38+00:00'
x-okfoo-source-hash: bc9c77c82518cfcb904141d3a160561327eb03a525aa4dda736c9151fc04adb5
---

# Overview

Auto-generated concept for `Dockerfile`.

## Metadata

| Field | Value |
| --- | --- |
| Type | File |
| Language | unknown |
| Path | `Dockerfile` |
| Bytes | 706 |
| Lines | 25 |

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
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8765/health', timeout=3)"

ENTRYPOINT ["okfoo"]
CMD ["dashboard", "--host", "0.0.0.0", "--port", "8765"]
```
