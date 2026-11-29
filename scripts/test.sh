#!/usr/bin/env bash
# Tests: backend (pytest on a real PostgreSQL) and frontend (vitest).
# The backend tests create their own throw-away database on the PostgreSQL of docker-compose.yml (docker compose up -d db), or on the one
# named by TEST_DATABASE_URL / TEST_ADMIN_DATABASE_URL (see .env.example). They never touch the development data.
set -euo pipefail
cd "$(dirname "$0")/.."

db_port="${POSTGRES_PORT:-5432}"
db_up() { python3 -c "import socket,sys; s=socket.socket(); s.settimeout(1); sys.exit(s.connect_ex(('127.0.0.1', $db_port)))" 2>/dev/null; }
if ! db_up; then
  if command -v docker >/dev/null 2>&1; then
    echo "Starting PostgreSQL (docker compose up -d --wait db)…"
    docker compose up -d --wait db
  else
    echo "No PostgreSQL on port $db_port and no Docker. Start PostgreSQL and set TEST_DATABASE_URL (see .env.example)." >&2
    exit 1
  fi
fi

(cd backend && uv sync --frozen --quiet && uv run pytest)
[ -d frontend/node_modules ] || npm --prefix frontend ci
npm --prefix frontend test
