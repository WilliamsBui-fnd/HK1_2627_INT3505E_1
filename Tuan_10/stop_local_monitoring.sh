#!/bin/sh
set -eu
cd "$(dirname "$0")"
for name in traffic grafana prometheus api; do
    pid_file=".local/$name.pid"
    if [ -f "$pid_file" ]; then
        pid="$(cat "$pid_file")"
        case "$(ps -p "$pid" -o command= 2>/dev/null || true)" in
            *"$name"*|*gunicorn*|*prometheus*) kill "$pid" 2>/dev/null || true ;;
        esac
        python3 - "$pid_file" <<'PY'
from pathlib import Path
import sys
Path(sys.argv[1]).unlink(missing_ok=True)
PY
    fi
done
echo "Local monitoring stopped"
