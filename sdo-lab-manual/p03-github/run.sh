#!/usr/bin/env bash
# Practical 3: create the GitHub repository, push, pull request, issue, clone/pull.
# Runs once: it creates vandit-cloud/sdo-devops-lab on GitHub.
source "$(dirname "$0")/../scripts/lib.sh"
REPO=vandit-cloud/sdo-devops-lab
cd "$WORK/devops-lab" && rm -rf "$WORK/teammate"
capture p03-github

note "Step 1: check the GitHub CLI and the login"
run gh --version
run gh api user --jq .login

note "Step 2: create the repository on GitHub and push main"
run gh repo create $REPO --public --description "'AIT DevOps lab demo app'" --source . --remote origin --push
run git remote -v
run git branch -vv
run gh repo view $REPO --json nameWithOwner,visibility,url --jq "'.nameWithOwner + \"  \" + .visibility + \"  \" + .url'"

note "Step 3: add the Jenkinsfile on a branch and open a pull request"
run git switch -c feature/jenkinsfile
cp "$LAB/app/Jenkinsfile" .
run git add Jenkinsfile
run git commit -m '"Add Jenkins CI pipeline"'
run git push -u origin feature/jenkinsfile
run gh pr create --base main --head feature/jenkinsfile --title "'Add Jenkins CI pipeline'" \
  --body "'Adds a declarative Jenkinsfile with Checkout, Install, Test and Package stages.'"
run gh pr list
run gh pr merge feature/jenkinsfile --merge --delete-branch
run git log --oneline -3

note "Step 4: record planned work as an issue"
run gh issue create --title "'Add Kubernetes manifests'" --body "'Deployment and Service for the demo app (Practical 9).'"
run gh issue list

note "Step 5: a teammate clones the repository and pushes a change"
run git clone https://github.com/$REPO.git ../teammate
printf '\n## Team\n\nRepository managed with Git and GitHub.\n' >> "$WORK/teammate/README.md"
run git -C ../teammate commit -am '"Add Team section to README"'
run git -C ../teammate push

note "Step 6: fetch and pull the teammate's change"
run git fetch origin
run git status -sb
run git pull
run git log --oneline -4
