#!/bin/sh
set -eu

# Scaffold phase: container is healthy while waiting for Vite (M-03).
if [ ! -f /app/package.json ]; then
    exit 0
fi

node -e "
fetch('http://127.0.0.1:5173/')
  .then((res) => process.exit(res.ok ? 0 : 1))
  .catch(() => process.exit(1));
"
