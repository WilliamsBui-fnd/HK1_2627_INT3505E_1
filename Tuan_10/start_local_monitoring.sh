#!/bin/sh
set -eu
cd "$(dirname "$0")"
base="$PWD"
local_dir="$base/.local"
prom="$local_dir/prometheus-2.55.1.darwin-amd64/prometheus"
promtool="$local_dir/prometheus-2.55.1.darwin-amd64/promtool"
grafana="$local_dir/grafana-v11.3.1/bin/grafana"
for executable in "$prom" "$promtool" "$grafana" "$base/.venv/bin/gunicorn"; do
    if [ ! -x "$executable" ]; then
        echo "Missing $executable; see README.md for local setup" >&2
        exit 1
    fi
done
mkdir -p "$local_dir/logs" "$local_dir/provisioning/datasources" \
    "$local_dir/provisioning/dashboards" "$local_dir/grafana-data" "$local_dir/prometheus-data"
if [ ! -f "$local_dir/local.env" ]; then
    jwt_secret="$(.venv/bin/python -c 'import secrets; print(secrets.token_hex(32))')"
    demo_password="$(.venv/bin/python -c 'import secrets; print(secrets.token_hex(16))')"
    admin_password="$(.venv/bin/python -c 'import secrets; print(secrets.token_hex(16))')"
    {
        echo "JWT_SECRET=$jwt_secret"
        echo "DEMO_PASSWORD=$demo_password"
        echo "GRAFANA_ADMIN_PASSWORD=$admin_password"
    } > "$local_dir/local.env"
    chmod 600 "$local_dir/local.env"
fi
. "$local_dir/local.env"
export JWT_SECRET DEMO_PASSWORD
export DEMO_EMAIL=student@example.com
export DATABASE_URL="sqlite:///$local_dir/week10.db"
export RATELIMIT_STORAGE_URI=memory://
export FORCE_HTTPS=false
.venv/bin/flask --app app:create_app init-demo >/dev/null

cat > "$local_dir/prometheus-local.yml" <<EOF
global:
  scrape_interval: 5s
  evaluation_interval: 5s
rule_files:
  - "$base/rules/alert.yml"
scrape_configs:
  - job_name: flask-api
    static_configs:
      - targets: ['127.0.0.1:5010']
EOF
"$promtool" check config "$local_dir/prometheus-local.yml"

cat > "$local_dir/provisioning/datasources/prometheus.yml" <<EOF
apiVersion: 1
datasources:
  - name: Prometheus
    type: prometheus
    access: proxy
    url: http://127.0.0.1:9090
    isDefault: true
    uid: prometheus
EOF
cat > "$local_dir/provisioning/dashboards/dashboards.yml" <<EOF
apiVersion: 1
providers:
  - name: Orders API
    orgId: 1
    folder: SOA
    type: file
    disableDeletion: false
    options:
      path: "$base/grafana"
EOF

start_service() {
    name="$1"
    shift
    pid_file="$local_dir/$name.pid"
    if [ -f "$pid_file" ] && kill -0 "$(cat "$pid_file")" 2>/dev/null; then
        echo "$name already running"
        return
    fi
    nohup nice -n 10 "$@" > "$local_dir/logs/$name.log" 2>&1 < /dev/null &
    echo $! > "$pid_file"
    echo "started $name (pid $(cat "$pid_file"))"
}

start_service api .venv/bin/gunicorn --workers 1 --bind 127.0.0.1:5010 wsgi:app
start_service prometheus "$prom" --config.file="$local_dir/prometheus-local.yml" \
    --storage.tsdb.path="$local_dir/prometheus-data" \
    --storage.tsdb.retention.time=2h --web.listen-address=127.0.0.1:9090
export GF_PATHS_DATA="$local_dir/grafana-data"
export GF_PATHS_LOGS="$local_dir/logs"
export GF_PATHS_PROVISIONING="$local_dir/provisioning"
export GF_SERVER_HTTP_ADDR=127.0.0.1
export GF_SERVER_HTTP_PORT=3000
export GF_SECURITY_ADMIN_PASSWORD="$GRAFANA_ADMIN_PASSWORD"
export GF_AUTH_ANONYMOUS_ENABLED=true
export GF_AUTH_ANONYMOUS_ORG_ROLE=Viewer
start_service grafana "$grafana" server --homepath "$local_dir/grafana-v11.3.1"
start_service traffic sh "$base/traffic_local.sh"
echo "Dashboard: http://127.0.0.1:3000/d/orders-red/orders-api-red"
