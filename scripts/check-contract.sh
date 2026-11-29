#!/usr/bin/env bash
# The API contract over HTTP (docs/api-contract.yaml) against a running backend: scripts/check-contract.sh [base-url] (default http://localhost:8080).
# Used by CI after `docker compose up`. Exit code 1 when any check fails.
set -uo pipefail
api="${1:-${STARTER_API_URL:-http://localhost:8080}}"
failed=0
ok() { echo "PASS  $1"; }
bad() { echo "FAIL  $1 ($2)"; failed=1; }

code=000
for _ in $(seq 1 90); do
  code=$(curl -s -o /tmp/contract-health.json -w '%{http_code}' "$api/api/health" || true)
  [ "$code" = 200 ] && break
  sleep 2
done
if [ "$code" = 200 ]; then ok "GET /api/health answers 200"; else bad "GET /api/health answers 200" "status $code"; fi

fields=0
for f in status version database migration; do grep -q "\"$f\"" /tmp/contract-health.json || fields=1; done
if [ "$fields" = 0 ]; then ok "GET /api/health has status, version, database, migration"; else bad "health fields" "$(cat /tmp/contract-health.json)"; fi
grep -q '"database" *: *"ok"' /tmp/contract-health.json && ok "database is ok" || bad "database is ok" "$(cat /tmp/contract-health.json)"

body='{"email":"nobody@example.com","password":"wrong-password"}'
code=$(curl -s -o /tmp/contract-login.json -w '%{http_code}' -X POST -H 'content-type: application/json' -d "$body" "$api/api/auth/login")
if [ "$code" = 401 ] && grep -q '"code" *: *"invalid_credentials"' /tmp/contract-login.json; then ok "POST /api/auth/login with wrong data answers 401 invalid_credentials"; else bad "POST /api/auth/login with wrong data" "status $code"; fi

ctype=$(curl -s -o /dev/null -w '%{content_type}' -X POST -H 'content-type: application/json' -d "$body" "$api/api/auth/login")
case "$ctype" in application/problem+json*) ok "errors are application/problem+json";; *) bad "errors are application/problem+json" "$ctype";; esac

code=$(curl -s -o /dev/null -w '%{http_code}' "$api/api/auth/session")
if [ "$code" = 401 ]; then ok "GET /api/auth/session without a cookie answers 401"; else bad "GET /api/auth/session without a cookie" "status $code"; fi

code=$(curl -s -o /dev/null -w '%{http_code}' -X POST "$api/api/auth/logout")
if [ "$code" = 204 ]; then ok "POST /api/auth/logout answers 204"; else bad "POST /api/auth/logout" "status $code"; fi

exit $failed
