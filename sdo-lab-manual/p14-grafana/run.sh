#!/usr/bin/env bash
# Practical 14: Grafana dashboard on top of the Practical 13 Prometheus stack.
source "$(dirname "$0")/../scripts/lib.sh"
cd "$LAB/p14-grafana"
(cd ../p13-prometheus && docker compose down -v >/dev/null 2>&1)
docker compose down -v >/dev/null 2>&1
docker compose pull -q >/dev/null 2>&1
capture p14-grafana

note "Step 1: start Prometheus, the app and Grafana (the compose file includes Practical 13's file)"
run docker compose up -d
sleep 25
run docker compose ps --format "'table {{.Name}}\t{{.Image}}\t{{.Ports}}'"
run curl -s http://localhost:3001/api/health

note "Step 2: the Prometheus data source was created from provisioning/datasources/prometheus.yml"
run "curl -s -u admin:admin123 http://localhost:3001/api/datasources | jq -r '.[] | \"\(.name)  \(.type)  \(.url)  default=\(.isDefault)\"'"
run "curl -s -u admin:admin123 http://localhost:3001/api/datasources/uid/prometheus/health | jq -r '.status + \": \" + .message'"

note "Step 3: the dashboard was loaded from dashboards/ait-demo.json"
run "curl -s -u admin:admin123 'http://localhost:3001/api/search?type=dash-db' | jq -r '.[] | \"\(.folderTitle) / \(.title)  ->  \(.url)\"'"
run "curl -s -u admin:admin123 http://localhost:3001/api/dashboards/uid/ait-demo | jq -r '.dashboard.panels[] | \"\(.type)\t\(.title)\"'"

note "Step 4: Grafana asks Prometheus for the data of a panel (requests per second)"
run "curl -s -u admin:admin123 'http://localhost:3001/api/datasources/proxy/uid/prometheus/api/v1/query' --data-urlencode 'query=sum(rate(http_requests_total[1m]))' | jq -r '.data.result[0].value[1]'"
