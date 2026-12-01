#!/bin/sh
# Small, continuous sample so Grafana panels stay populated for screenshots.
while :; do
    curl -s -o /dev/null http://127.0.0.1:5010/healthz
    curl -s -o /dev/null http://127.0.0.1:5010/api/orders
    sleep 5
done
