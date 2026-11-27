#!/usr/bin/env bash
# Practical 5: CI pipeline (Jenkinsfile) - a broken commit is caught automatically, then fixed.
# Needs Jenkins from Practical 4 running, and a clone of the GitHub repo that can push.
source "$(dirname "$0")/../scripts/lib.sh"
cd "$LAB/p05-ci-pipeline"
REPO_DIR=${REPO_DIR:-/workspaces/sdo-devops-lab}
jenkins-cli() { java -jar "$WORK/jenkins-cli.jar" -s http://localhost:8090/ "$@"; }
last_build() { curl -s http://localhost:8090/job/ait-demo-pipeline/lastBuild/buildNumber; }
wait_for_build() {  # wait until build $1 has started and finished
  until [ "$(last_build)" = "$1" ]; do sleep 10; done
  until curl -s "http://localhost:8090/job/ait-demo-pipeline/$1/api/json?tree=building" | grep -q '"building":false'; do sleep 5; done
}
git -C "$REPO_DIR" pull -q
capture p05-ci-pipeline

note "Step 1: the Jenkinsfile is stored in the repository"
run git -C "$REPO_DIR" log --oneline -1 -- Jenkinsfile

note "Step 2: create a Pipeline job that reads the Jenkinsfile from GitHub (Poll SCM every 5 minutes)"
run 'jenkins-cli create-job ait-demo-pipeline < job-config.xml'
run jenkins-cli build ait-demo-pipeline -s -v

note "Step 3: a developer pushes a change that breaks a test"
sed -i "s/res.json({ status: 'ok' })/res.json({ status: 'up' })/" "$REPO_DIR/src/app.js"
run git -C "$REPO_DIR" diff
run git -C "$REPO_DIR" commit -qam "'Change health status text'"
run git -C "$REPO_DIR" push -q origin main
note "No one starts Jenkins by hand: it polls GitHub, finds the new commit and starts build #2"
wait_for_build 2
run "jenkins-cli console ait-demo-pipeline 2 | head -3"
run "jenkins-cli console ait-demo-pipeline 2 | sed -n '/not ok/,/^  \.\.\./p' | head -30"
run "jenkins-cli console ait-demo-pipeline 2 | tail -12"

note "Step 4: fix it by reverting the bad commit; Jenkins builds again by itself"
run git -C "$REPO_DIR" revert --no-edit HEAD
run git -C "$REPO_DIR" push -q origin main
wait_for_build 3
run "jenkins-cli console ait-demo-pipeline 3 | head -3"
run "jenkins-cli console ait-demo-pipeline 3 | tail -4"

note "Step 5: build history of the pipeline"
run "curl -s 'http://localhost:8090/job/ait-demo-pipeline/api/json?tree=builds\[number,result,duration\]' | jq -r '.builds[] | \"#\(.number)  \(.result)  \(.duration/1000|floor) s\"'"
