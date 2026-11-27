#!/usr/bin/env bash
# Practical 4: Jenkins in Docker + a freestyle job that builds the app from GitHub.
source "$(dirname "$0")/../scripts/lib.sh"
cd "$LAB/p04-jenkins"
kind delete cluster --name ait-lab >/dev/null 2>&1
docker rm -f jenkins >/dev/null 2>&1; docker volume rm jenkins_home >/dev/null 2>&1
docker pull -q jenkins/jenkins:lts-jdk17 >/dev/null; docker pull -q node:22-bookworm-slim >/dev/null
capture p04-jenkins

# jenkins-cli = the Jenkins command-line client (jenkins-cli.jar) talking to http://localhost:8090/
mkdir -p "$WORK"
jenkins-cli() { java -jar "$WORK/jenkins-cli.jar" -s http://localhost:8090/ "$@"; }

note "Step 1: build a Jenkins image with Node.js and the plugins (Dockerfile + plugins.txt)"
run docker build -q -t ait-jenkins:lts .
run docker images ait-jenkins

note "Step 2: start Jenkins; its data is kept in the volume jenkins_home"
run docker run -d --name jenkins -p 8090:8080 -v jenkins_home:/var/jenkins_home ait-jenkins:lts
until curl -sf -o /dev/null http://localhost:8090/login; do sleep 3; done
run 'docker logs jenkins 2>&1 | grep -E "Jenkins is fully up and running|Started Jenkins"'
curl -so "$WORK/jenkins-cli.jar" http://localhost:8090/jnlpJars/jenkins-cli.jar
note "jenkins-cli = java -jar jenkins-cli.jar -s http://localhost:8090/ (downloaded from Jenkins at /jnlpJars/jenkins-cli.jar)"
run jenkins-cli version
run "jenkins-cli list-plugins | grep -E '^(git|workflow-aggregator|junit|pipeline-stage-view) '"
run docker exec jenkins sh -c "'node --version; npm --version; git --version'"

note "Step 3: create the freestyle job from its configuration (Git URL, Poll SCM, build steps, archive)"
run 'jenkins-cli create-job ait-demo-build < job-config.xml'
run jenkins-cli list-jobs

note "Step 4: run the build and show the console output"
run jenkins-cli build ait-demo-build -s -v

note "Step 5: the archived build artifact"
run docker exec jenkins ls -l /var/jenkins_home/jobs/ait-demo-build/builds/1/archive
