"""Check a real local Prometheus scrape and the provisioned Grafana dashboard."""

import json
from urllib.parse import urlencode
from urllib.request import urlopen


def get_json(url):
    with urlopen(url, timeout=5) as response:
        return json.load(response)


prometheus = "http://127.0.0.1:9090"
grafana = "http://127.0.0.1:3000"
targets = get_json(prometheus + "/api/v1/targets")["data"]["activeTargets"]
assert any(target["labels"]["job"] == "flask-api" and target["health"] == "up"
           for target in targets)
print("Prometheus scrape: flask-api UP")

datasource = get_json(grafana + "/api/datasources/uid/prometheus/health")
assert datasource["status"] == "OK"
print("Grafana datasource: OK")

dashboard = get_json(grafana + "/api/dashboards/uid/orders-red")["dashboard"]
assert len(dashboard["panels"]) == 4
for panel in dashboard["panels"]:
    query = panel["targets"][0]["expr"]
    result = get_json(prometheus + "/api/v1/query?" + urlencode({"query": query}))
    assert result["status"] == "success" and result["data"]["result"]
    print(f"Panel: {panel['title']} - data present")

rules = get_json(prometheus + "/api/v1/rules")["data"]["groups"]
assert any(rule["name"] == "ApiHighErrorRate" for group in rules for rule in group["rules"])
print("Alert rule: ApiHighErrorRate loaded")
