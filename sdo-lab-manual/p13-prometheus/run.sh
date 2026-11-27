#!/usr/bin/env bash
# Practical 13: monitor the app and the host with Prometheus.
source "$(dirname "$0")/../scripts/lib.sh"
cd "$LAB/p13-prometheus"
docker rm -f tf-redis tf-app-1 tf-app-2 tf-app-3 >/dev/null 2>&1
docker compose down -v >/dev/null 2>&1
docker compose pull -q >/dev/null 2>&1
capture p13-prometheus

# promql 'query' = ask Prometheus' HTTP API and print each series with its value
promql() {
  curl -s http://localhost:9090/api/v1/query --data-urlencode "query=$1" \
    | jq -r '.data.result[] | "\(.metric | del(.__name__) | to_entries | map("\(.key)=\(.value)") | join(" "))  =>  \(.value[1])"'
}

note "Step 1: start the app, a traffic generator, Node Exporter and Prometheus"
run docker compose up -d
sleep 30
run docker compose ps --format "'table {{.Name}}\t{{.Image}}\t{{.Ports}}'"

note "Step 2: the app exposes metrics in Prometheus text format at /metrics"
run "curl -s http://localhost:8080/metrics | grep -E '^(# (HELP|TYPE) )?http_requests_total' | head -8"

note "Step 3: Prometheus scrapes three targets every 5 seconds"
run "curl -s http://localhost:9090/api/v1/targets | jq -r '.data.activeTargets[] | \"\(.labels.job)  \(.scrapeUrl)  \(.health)\"'"

note "Step 4: PromQL queries (promql = curl to /api/v1/query)"
run promql "'up'"
run promql "'sum by (route) (rate(http_requests_total[1m]))'"
run promql "'histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[1m])))'"
run promql "'process_resident_memory_bytes{job=\"ait-demo\"}'"
run promql "'100 - 100 * avg(rate(node_cpu_seconds_total{mode=\"idle\"}[1m]))'"

note "Step 5: alert rules"
run "curl -s http://localhost:9090/api/v1/rules | jq -r '.data.groups[].rules[] | \"\(.name)  \(.state)  \(.query)\"'"

note "Step 6: stop the app - the AppDown alert fires"
run docker compose stop web
sleep 40
run "curl -s http://localhost:9090/api/v1/alerts | jq -r '.data.alerts[] | \"\(.labels.alertname)  \(.state)  \(.labels.severity)  \(.annotations.summary)\"'"
run promql "'up{job=\"ait-demo\"}'"
