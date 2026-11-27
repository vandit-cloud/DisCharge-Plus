#!/usr/bin/env bash
# Practical 9: deploy the app to a local Kubernetes cluster (kind).
source "$(dirname "$0")/../scripts/lib.sh"
cd "$LAB/p09-kubernetes"
(cd ../p08-compose && docker compose down -v >/dev/null 2>&1)
kind delete cluster --name ait-lab >/dev/null 2>&1
capture p09-kubernetes

count_pods() {
  for i in $(seq "$1"); do curl -s http://localhost:30080/api/info | grep -o '"hostname":"[^"]*"'; done | sort | uniq -c
}

note "Step 1: create a cluster with one control-plane and two worker nodes"
run kind create cluster --config kind-config.yaml
run kubectl cluster-info
run kubectl get nodes -o wide

note "Step 2: copy the images built in Practical 6 into the cluster nodes"
run kind load docker-image ait-devops-demo:1.0 ait-devops-demo:2.0 --name ait-lab

note "Step 3: create the Deployment (3 replicas) and the Service"
run kubectl apply -f ../app/k8s/
run kubectl annotate deployment/ait-demo kubernetes.io/change-cause="'First release, version 1.0'"
run kubectl rollout status deployment/ait-demo --timeout=120s
run kubectl get deployments,replicasets
run kubectl get pods -o wide
run kubectl get service ait-demo

sleep 6  # give kube-proxy time to add the new pods to the Service rules
note "Step 4: open the app through the NodePort service - 15 requests counted per pod"
run curl -s http://localhost:30080/api/info
run count_pods 15

note "Step 5: scale to 5 replicas"
run kubectl scale deployment/ait-demo --replicas=5
run kubectl rollout status deployment/ait-demo --timeout=120s
run kubectl get pods -o wide

note "Step 6: self-healing - delete a pod and Kubernetes creates a new one"
POD=$(kubectl get pods -l app=ait-demo -o jsonpath='{.items[0].metadata.name}')
run kubectl delete pod "$POD"
run kubectl get pods
sleep 8
run kubectl get pods

note "Step 7: rolling update to version 2.0 (one pod at a time, no downtime)"
run kubectl set image deployment/ait-demo app=ait-devops-demo:2.0
run kubectl annotate deployment/ait-demo kubernetes.io/change-cause="'Update to version 2.0'"
run kubectl rollout status deployment/ait-demo --timeout=180s
sleep 6
run curl -s http://localhost:30080/api/info
run kubectl rollout history deployment/ait-demo

note "Step 8: roll back to the previous version"
run kubectl rollout undo deployment/ait-demo
run kubectl rollout status deployment/ait-demo --timeout=180s
sleep 6
run curl -s http://localhost:30080/api/info
run kubectl get replicasets
