#!/usr/bin/env bash
# Practical 6: build Docker images for the demo app.
source "$(dirname "$0")/../scripts/lib.sh"
docker rmi -f ait-devops-demo:1.0 ait-devops-demo:2.0 ait-devops-demo:latest >/dev/null 2>&1
docker builder prune -af >/dev/null 2>&1
cd "$LAB/app"
capture p06-docker-images

note "Step 1: check Docker"
run docker version --format "'Client {{.Client.Version}}, Server {{.Server.Version}} ({{.Server.Os}}/{{.Server.Arch}})'"

note "Step 2: build version 1.0 from the Dockerfile"
run cat .dockerignore
run docker build -t ait-devops-demo:1.0 .

note "Step 3: list the image and its layers"
run docker images ait-devops-demo
run docker history ait-devops-demo:1.0 --format "'table {{.CreatedBy}}\t{{.Size}}'" --no-trunc=false

note "Step 4: inspect the image configuration"
run docker image inspect ait-devops-demo:1.0 --format "'User: {{.Config.User}}  WorkingDir: {{.Config.WorkingDir}}  Ports: {{.Config.ExposedPorts}}'"
run docker image inspect ait-devops-demo:1.0 --format "'Env: {{.Config.Env}}'"
run docker image inspect ait-devops-demo:1.0 --format "'Cmd: {{.Config.Cmd}}  Healthcheck: {{.Config.Healthcheck.Test}}'"

note "Step 5: build version 2.0 - only the changed layers are rebuilt (cache)"
run docker build --build-arg APP_VERSION=2.0.0 -t ait-devops-demo:2.0 .

note "Step 6: tag and list"
run docker tag ait-devops-demo:2.0 ait-devops-demo:latest
run docker images ait-devops-demo
run docker run --rm ait-devops-demo:2.0 node -e "'console.log(\"APP_VERSION =\", process.env.APP_VERSION)'"
