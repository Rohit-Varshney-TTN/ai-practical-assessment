# Support Ticket Management System — Backend image scaffold
# Dependencies and Django app are added in later milestones (M-02, M-04).

FROM python:3.14-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        libpq5 \
        libpq-dev \
        gcc \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid 1000 appgroup \
    && useradd --uid 1000 --gid appgroup --create-home --shell /bin/bash appuser

WORKDIR /app

# Uncomment when backend/requirements/ exists (M-02+):
# COPY backend/requirements/ /tmp/requirements/
# RUN pip install --no-cache-dir -r /tmp/requirements/dev.txt

COPY docker/backend/entrypoint.sh /entrypoint.sh
COPY docker/backend/healthcheck.sh /healthcheck.sh
RUN chmod +x /entrypoint.sh /healthcheck.sh

RUN chown -R appuser:appgroup /app

USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=40s --retries=3 \
    CMD ["/healthcheck.sh"]

ENTRYPOINT ["/entrypoint.sh"]
CMD ["sleep", "infinity"]
