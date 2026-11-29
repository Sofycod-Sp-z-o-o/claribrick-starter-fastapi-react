#!/usr/bin/env bash
# Format: backend (ruff format) and frontend (prettier). `scripts/format.sh --check` only checks and changes nothing.
set -euo pipefail
cd "$(dirname "$0")/.."
check=false
[ "${1:-}" = "--check" ] && check=true
(cd backend && uv sync --frozen --quiet)
[ -d frontend/node_modules ] || npm --prefix frontend ci
if $check; then
  (cd backend && uv run ruff format --check .)
  npm --prefix frontend run format:check
else
  (cd backend && uv run ruff format . && uv run ruff check --fix .)
  npm --prefix frontend run format
fi
