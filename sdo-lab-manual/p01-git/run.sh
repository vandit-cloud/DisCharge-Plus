#!/usr/bin/env bash
# Practical 1: check the Git installation, create a repository, make the first commits.
source "$(dirname "$0")/../scripts/lib.sh"
rm -rf "$WORK/devops-lab" && mkdir -p "$WORK/devops-lab" && cd "$WORK/devops-lab"
capture p01-git

note "Step 1: check the installation and the user identity"
run git --version
run git config --global user.name
run git config --global user.email

note "Step 2: create the repository"
run git init -b main
run git config core.autocrlf false
run git status

note "Step 3: first commit"
cp "$LAB/app/README.md" .
run git status --short
run git add README.md
run git status --short
run git commit -m '"Add README"'

note "Step 4: add the application code"
cp -r "$LAB/app/package.json" "$LAB/app/package-lock.json" "$LAB/app/.gitignore" "$LAB/app/src" .
run git status --short
run git add .
run git commit -m '"Add Express demo app"'

note "Step 5: change a file, see the difference, commit again"
printf '\nMaintained by the BCA Semester 5 DevOps lab, AIT.\n' >> README.md
run git diff
run git commit -am '"Add maintainer line to README"'

note "Step 6: view the history"
run git log --oneline
run git log -1 --stat
