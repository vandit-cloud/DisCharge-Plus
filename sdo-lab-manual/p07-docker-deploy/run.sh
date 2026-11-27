#!/usr/bin/env bash
# Practical 7: run, inspect, update and remove containers.
source "$(dirname "$0")/../scripts/lib.sh"
docker rm -f demo demo-v2 >/dev/null 2>&1
capture p07-docker-deploy

note "Step 1: start a container in the background, port 8080 on the host -> 3000 in the container"
run docker run -d --name demo -p 8080:3000 ait-devops-demo:1.0
sleep 3
run docker ps --format "'table {{.Names}}\t{{.Image}}\t{{.Ports}}\t{{.Status}}'"

note "Step 2: use the application"
run curl -s http://localhost:8080/api/health
run curl -s http://localhost:8080/api/info
run curl -s http://localhost:8080/api/visits
run curl -s http://localhost:8080/api/visits

note "Step 3: logs and a shell command inside the container"
run docker logs demo
run docker exec demo sh -c "'whoami; hostname; ls /app'"

note "Step 4: deploy version 2.0 next to it with an environment variable and a restart policy"
run docker run -d --name demo-v2 -p 8081:3000 --restart unless-stopped -e APP_VERSION=2.0.0 ait-devops-demo:2.0
sleep 3
run curl -s http://localhost:8081/api/info
run docker inspect demo-v2 --format "'Restart policy: {{.HostConfig.RestartPolicy.Name}}'"
run docker exec demo-v2 printenv APP_VERSION

note "Step 5: health check status (Docker runs the HEALTHCHECK every 30 s)"
sleep 32
run docker ps --format "'table {{.Names}}\t{{.Image}}\t{{.Ports}}\t{{.Status}}'"
run docker stats --no-stream --format "'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}'"

note "Step 6: the restart policy brings a crashed container back"
run docker exec demo-v2 kill 1
sleep 3
run docker ps --filter name=demo-v2 --format "'table {{.Names}}\t{{.Status}}'"
run docker inspect demo-v2 --format "'RestartCount: {{.RestartCount}}'"

note "Step 7: stop and remove the first container"
run docker stop demo
run docker rm demo
run docker ps -a --format "'table {{.Names}}\t{{.Image}}\t{{.Status}}'"
