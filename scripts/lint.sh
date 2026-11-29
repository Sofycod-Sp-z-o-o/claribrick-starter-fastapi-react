#!/usr/bin/env bash
# Lint: backend (ruff, mypy) and frontend (eslint, tsc). Works on a fresh clone: it installs what is missing (uv, npm).
set -euo pipefail
cd "$(dirname "$0")/.."
(cd backend && uv sync --frozen --quiet && uv run ruff check . && uv run mypy)
[ -d frontend/node_modules ] || npm --prefix frontend ci
npm --prefix frontend run lint
