#!/usr/bin/env bash
# Practical 8: multi-container application with Docker Compose.
source "$(dirname "$0")/../scripts/lib.sh"
cd "$LAB/p08-compose"
docker rm -f demo demo-v2 >/dev/null 2>&1
docker compose down -v >/dev/null 2>&1
docker compose pull -q proxy cache >/dev/null 2>&1
capture p08-compose

# count replies per container: prints "  N "hostname":"<container id>""
count_hosts() {
  for i in $(seq "$1"); do curl -s http://localhost:8080/api/info | grep -o '"hostname":"[^"]*"'; done | sort | uniq -c
}

note "Step 1: check the Compose file"
run docker compose version
run docker compose config --services

note "Step 2: start all services in the background"
run docker compose up -d
sleep 8
run docker compose ps --format "'table {{.Name}}\t{{.Image}}\t{{.Ports}}\t{{.Status}}'"

note "Step 3: Nginx spreads the requests over the two app containers"
note "10 requests: replies counted per container (hostname)"
run count_hosts 10

note "Step 4: both app containers share one visit counter stored in Redis"
run 'for i in 1 2 3; do curl -s http://localhost:8080/api/visits; echo; done'
run docker compose exec -T cache redis-cli GET visits

note "Step 5: logs of one service"
run docker compose logs web

note "Step 6: scale the web service to 3 containers"
run docker compose up -d --scale web=3
sleep 5
run docker compose ps web --format "'table {{.Name}}\t{{.Status}}'"
note "Nginx looks up the name web only when it starts, so restart it to use the new container"
run docker compose restart proxy
sleep 2
run count_hosts 12

note "Step 7: stop everything, start again - the Redis volume keeps the data"
run docker compose down
run docker volume ls --filter name=p08-compose
run docker compose up -d
sleep 8
run curl -s http://localhost:8080/api/visits
