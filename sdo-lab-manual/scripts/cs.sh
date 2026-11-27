#!/usr/bin/env bash
# Run a practical on the GitHub codespace and copy its transcript back.
#   bash scripts/cs.sh p06-docker-images        (runs p06-docker-images/run.sh)
CS=${CS:-sdo-lab-4jrvwx5v59wqfq64r}
cd "$(dirname "$0")/.."
# Windows tools sometimes save CRLF line endings, which bash on Linux cannot run
find . -name "*.sh" -not -path "./node_modules/*" -exec sed -i 's/\r$//' {} +
tar --exclude=node_modules --exclude=work --exclude=tools --exclude=screenshots --exclude=outputs -cf - . \
  | gh codespace ssh -c "$CS" -- 'mkdir -p ~/lab && tar -xf - -C ~/lab'
gh codespace ssh -c "$CS" -- "cd ~/lab && timeout 900 bash $1/run.sh > ~/lab/last-run.log 2>&1; echo exit=\$?; tail -5 ~/lab/last-run.log"
for f in $(gh codespace ssh -c "$CS" -- "cd ~/lab/outputs && ls ${2:-${1%%-*}}*.txt 2>/dev/null"); do
  gh codespace ssh -c "$CS" -- "cat ~/lab/outputs/$f" > "outputs/$f"
done
ls -l outputs | grep "${2:-${1%%-*}}"
