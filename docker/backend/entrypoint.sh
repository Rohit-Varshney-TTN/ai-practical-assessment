#!/bin/bash
set -euo pipefail

log() {
    echo "[entrypoint] $*"
}

wait_for_postgres() {
    local host="${POSTGRES_HOST:-db}"
    local port="${POSTGRES_PORT:-5432}"
    local user="${POSTGRES_USER:-postgres}"
    local retries=30
    local count=0

    log "Waiting for PostgreSQL at ${host}:${port}..."

    while ! python -c "
import socket
import sys
socket.setdefaulttimeout(1)
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
try:
    s.connect(('${host}', ${port}))
except OSError:
    sys.exit(1)
finally:
    s.close()
" 2>/dev/null; do
        count=$((count + 1))
        if [[ "${count}" -ge "${retries}" ]]; then
            log "ERROR: PostgreSQL not available after ${retries} attempts."
            exit 1
        fi
        sleep 1
    done

    log "PostgreSQL is available."
}

wait_for_postgres

if [[ -f /app/manage.py ]]; then
    log "Running database migrations..."
    python manage.py migrate --noinput
    log "Starting application: $*"
    exec "$@"
fi

log "Django project not initialized yet (manage.py not found)."
log "Container will remain running until the backend scaffold is added (M-02)."
exec "$@"
