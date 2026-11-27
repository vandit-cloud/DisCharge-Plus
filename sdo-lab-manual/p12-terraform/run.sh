#!/usr/bin/env bash
# Practical 12: provision infrastructure (network + containers) with Terraform.
source "$(dirname "$0")/../scripts/lib.sh"
cd "$LAB/p12-terraform"
(cd ../p11-ansible && KEY_DIR=/tmp PUBKEY=x docker compose down -v >/dev/null 2>&1)
docker rm -f tf-redis tf-app-1 tf-app-2 tf-app-3 >/dev/null 2>&1; docker network rm tf-lab >/dev/null 2>&1
rm -rf .terraform .terraform.lock.hcl terraform.tfstate* tfplan
export TF_IN_AUTOMATION=1
capture p12-terraform

note "Step 1: check Terraform and download the Docker provider"
run terraform version
run terraform init

note "Step 2: format and validate the configuration"
run terraform fmt -check -diff
run terraform validate

note "Step 3: plan - see what will be created before changing anything"
run terraform plan -out=tfplan

note "Step 4: apply the plan"
run terraform apply tfplan
run terraform output
run terraform state list
run docker ps --filter name=tf- --format "'table {{.Names}}\t{{.Image}}\t{{.Ports}}'"
run curl -s http://localhost:8091/api/visits
run curl -s http://localhost:8092/api/visits

note "Step 5: change the code (3 app containers) - Terraform only adds the difference"
run terraform plan -var app_count=3 -compact-warnings
run terraform apply -auto-approve -var app_count=3
run terraform output app_urls

note "Step 6: destroy everything Terraform created"
run terraform destroy -auto-approve -var app_count=3
run docker ps --filter name=tf- --format "'table {{.Names}}'"
