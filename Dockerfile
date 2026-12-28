
# syntax=docker/dockerfile:1

FROM python:3.12-slim AS builder

WORKDIR /build

COPY requirements-prod.txt .
COPY wheelhouse-prod/ ./wheelhouse-prod/

RUN pip install --no-cache-dir --no-index \
    --find-links=./wheelhouse-prod \
    --prefix=/install \
    -r requirements-prod.txt


FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

RUN groupadd --system appgroup && \
    useradd --system --gid appgroup --create-home appuser

RUN mkdir -p /app/logs && \
    chown appuser:appgroup /app/logs

COPY --from=builder /install/ /usr/local/

COPY --chown=appuser:appgroup app/ ./app/
COPY --chown=appuser:appgroup artifacts/ ./artifacts/
COPY --chown=appuser:appgroup migrations/ ./migrations/
COPY --chown=appuser:appgroup alembic.ini ./

USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/v1/health', timeout=4)"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
