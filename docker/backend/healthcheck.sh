#!/bin/sh
set -eu

# Scaffold phase: container is healthy while waiting for Django (M-02).
if [ ! -f /app/manage.py ]; then
    exit 0
fi

python -c "
import urllib.request
import sys

try:
    urllib.request.urlopen('http://127.0.0.1:8000/api/v1/health/', timeout=3)
except Exception:
    sys.exit(1)
"
