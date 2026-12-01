#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p backups
filename="backups/soa_$(date -u +%Y%m%d_%H%M%S).sql"
docker compose --env-file .env exec -T db pg_dump -U app soa > "$filename"
echo "Backup written to $filename"
