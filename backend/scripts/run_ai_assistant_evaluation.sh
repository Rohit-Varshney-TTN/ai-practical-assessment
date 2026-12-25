#!/usr/bin/env bash
# Run the full AI assistant test suite and optional coverage report.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
export DJANGO_SETTINGS_MODULE="${DJANGO_SETTINGS_MODULE:-config.settings.test}"

JUNIT="${1:-$ROOT/test-results/ai-assistant-junit.xml}"
mkdir -p "$(dirname "$JUNIT")"

python -m pytest tests/ai_assistant \
  -v \
  --tb=short \
  --junitxml="$JUNIT" \
  "$@"

echo "JUnit report: $JUNIT"