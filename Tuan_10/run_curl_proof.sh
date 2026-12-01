#!/bin/sh
set -eu
cd "$(dirname "$0")"
temp_dir="$(mktemp -d)"
server_pid=""
cleanup() {
    [ -z "$server_pid" ] || kill "$server_pid" 2>/dev/null || true
    rm -rf "$temp_dir"
}
trap cleanup EXIT INT TERM
export DATABASE_URL="sqlite:///$temp_dir/lab.db"
export JWT_SECRET="local-proof-secret-with-more-than-32-bytes"
export DEMO_EMAIL="student@example.com"
export DEMO_PASSWORD="local-proof-password-only"
export FORCE_HTTPS=false
export RATELIMIT_STORAGE_URI=memory://
proof_port="${PROOF_PORT:-5011}"
.venv/bin/flask --app app:create_app init-demo >/dev/null
.venv/bin/flask --app app:create_app run --host 127.0.0.1 --port "$proof_port" > "$temp_dir/server.log" 2>&1 &
server_pid=$!
for _ in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20; do
    if curl -s -o /dev/null "http://127.0.0.1:$proof_port/healthz"; then break; fi
    sleep 0.2
done
base="http://127.0.0.1:$proof_port"
echo "Bai 2 - curl: JWT, validation, security headers, rate limit"
status=$(curl -s -o /dev/null -w '%{http_code}' -X POST "$base/api/orders" -H 'Content-Type: application/json' -d '{"item":"book","quantity":1}')
echo "JWT missing: $status (expected 401)"
[ "$status" = 401 ]
token=$(curl -s -X POST "$base/auth/login" -H 'Content-Type: application/json' -d '{"email":"student@example.com","password":"local-proof-password-only"}' | .venv/bin/python -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')
status=$(curl -s -o /dev/null -w '%{http_code}' -X POST "$base/api/orders" -H "Authorization: Bearer $token" -H 'Content-Type: application/json' -d '{"item":"book","quantity":1}')
echo "JWT valid + valid input: $status (expected 201)"
[ "$status" = 201 ]
status=$(curl -s -o /dev/null -w '%{http_code}' -X POST "$base/api/orders" -H "Authorization: Bearer $token" -H 'Content-Type: application/json' -d '{"item":"","quantity":1}')
echo "Invalid input: $status (expected 400)"
[ "$status" = 400 ]
header=$(curl -s -D - -o /dev/null "$base/api/orders" -H "Authorization: Bearer $token" -H 'X-Forwarded-Proto: https' | tr -d '\r' | grep '^Strict-Transport-Security:' || true)
echo "Security header: $header"
[ -n "$header" ]
for _ in 1 2 3 4 5 6 7 8; do
    curl -s -o /dev/null -X POST "$base/api/orders" -H "Authorization: Bearer $token" -H 'Content-Type: application/json' -d '{"item":"book","quantity":1}'
done
status=$(curl -s -o /dev/null -w '%{http_code}' -X POST "$base/api/orders" -H "Authorization: Bearer $token" -H 'Content-Type: application/json' -d '{"item":"book","quantity":1}')
echo "Rate limit: $status (expected 429)"
[ "$status" = 429 ]
status=$(curl -s -o /dev/null -w '%{http_code}' "$base/metrics")
echo "Metrics endpoint: $status (expected 200)"
[ "$status" = 200 ]
