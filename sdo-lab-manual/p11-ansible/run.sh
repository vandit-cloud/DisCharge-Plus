#!/usr/bin/env bash
# Practical 11: configure two Ubuntu servers with Ansible over SSH.
source "$(dirname "$0")/../scripts/lib.sh"
cd "$LAB/p11-ansible"
export KEY_DIR="$WORK/ansible-keys"
mkdir -p "$KEY_DIR"
[ -f "$KEY_DIR/id_ed25519" ] || ssh-keygen -t ed25519 -N "" -C ansible-controller -f "$KEY_DIR/id_ed25519" -q
export PUBKEY="$(cat "$KEY_DIR/id_ed25519.pub")"
docker compose down -v >/dev/null 2>&1
docker compose build -q >/dev/null 2>&1
capture p11-ansible

# on-controller = run a command on the Ansible control node
on-controller() { docker compose exec -T controller "$@"; }

note "Step 1: start the control node and the two managed servers (web1, web2)"
run docker compose up -d
sleep 3
run docker compose ps --format "'table {{.Name}}\t{{.Image}}\t{{.Status}}'"
note "on-controller = docker compose exec controller (run a command on the Ansible control node)"
run on-controller ansible --version

note "Step 2: inventory and ad-hoc commands (Ansible connects with SSH keys, no agent on the servers)"
run on-controller ansible-inventory --graph
run on-controller ansible all -m ping
run on-controller ansible all -m command -a "'cat /etc/os-release'" -o
run on-controller ansible webservers -m command -a "'which nginx'"

note "Step 3: run the playbook - install Nginx, deploy the page, start the service"
run on-controller ansible-playbook site.yml

note "Step 4: run it again - nothing changes because the servers are already in the wanted state (idempotent)"
run on-controller ansible-playbook site.yml

note "Step 5: check the result on both servers"
run on-controller curl -s http://web1/
run on-controller curl -s http://web2/

note "Step 6: change a variable - only the page is updated and the handler reloads Nginx"
run on-controller ansible-playbook site.yml -e "'site_title=\"AIT DevOps Lab (updated)\"'"
run "on-controller curl -s http://web1/ | grep h1"
