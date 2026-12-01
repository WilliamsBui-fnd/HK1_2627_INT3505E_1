#!/bin/sh
set -eu
cd "$(dirname "$0")"
image="${1:?usage: deploy.sh ghcr.io/owner/repo:sha}"
previous="$(cat .last-image 2>/dev/null || true)"
if docker compose --env-file .env ps --status running db | grep -q db; then
    ./backup_db.sh
fi
IMAGE="$image" docker compose --env-file .env pull api
if IMAGE="$image" docker compose --env-file .env up -d --no-build && \
   IMAGE="$image" docker compose --env-file .env exec -T api python -c 'import urllib.request; urllib.request.urlopen("http://127.0.0.1:8000/readyz", timeout=5)' ; then
    printf '%s\n' "$image" > .last-image
    echo "Deployed $image"
else
    echo "Readiness failed; rolling back" >&2
    if [ -n "$previous" ]; then
        IMAGE="$previous" docker compose --env-file .env up -d --no-build api
    fi
    exit 1
fi
