#!/usr/bin/env bash
# Practical 2: branches, fast-forward merge, three-way merge, merge conflict.
source "$(dirname "$0")/../scripts/lib.sh"
cd "$WORK/devops-lab"
capture p02-branching

note "Step 1: create a feature branch for the tests"
run git branch
run git switch -c feature/tests
cp -r "$LAB/app/test" .
run git add test
run git commit -m '"Add API tests"'
run npm install --no-audit --no-fund
run npm test

note "Step 2: a second developer branches from main for the Dockerfile"
run git switch main
run git switch -c feature/docker
cp "$LAB/app/Dockerfile" "$LAB/app/.dockerignore" .
run git add Dockerfile .dockerignore
run git commit -m '"Add Dockerfile"'
run git branch -v

note "Step 3: merge both branches into main"
run git switch main
run git merge feature/tests
run git merge --no-edit feature/docker

note "Step 4: two branches change the same line -> merge conflict"
run git switch -c feature/readme
sed -i 's/^A small Node.js + Express app.*/A small Node.js + Express app for learning Git, Docker and Kubernetes./' README.md
run git commit -am '"Describe the tools in README"'
run git switch main
sed -i 's/^A small Node.js + Express app.*/A small Node.js + Express app used in the BCA Semester 5 DevOps lab./' README.md
run git commit -am '"Mention the lab in README"'
run git merge feature/readme
run git status --short
run head -7 README.md

note "Step 5: resolve the conflict by keeping both ideas, then finish the merge"
sed -i -e '/^<<<<<<< /d' -e '/^=======/d' -e '/^>>>>>>> /d' \
  -e '/^A small Node.js + Express app for learning/d' \
  -e 's/^A small Node.js + Express app used in the BCA Semester 5 DevOps lab./A small Node.js + Express app used in the BCA Semester 5 DevOps lab for learning Git, Docker and Kubernetes./' README.md
run head -3 README.md
run git add README.md
run git commit --no-edit

note "Step 6: history graph and clean-up"
run git log --oneline --graph --all
run git branch --merged
run git branch -d feature/tests feature/docker feature/readme
run git branch
