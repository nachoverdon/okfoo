FROM python:3.13-slim AS runtime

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
