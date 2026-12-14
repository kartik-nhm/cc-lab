#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

echo "=========================================================="
echo "KUBERNETES PRACTICAL EXPERIMENT RUNNER"
echo "Resource Allocation, Scheduling, and Load Balancing"
echo "=========================================================="

echo ""
echo "[Step 1] Verifying Kubernetes cluster..."
kubectl get nodes -o wide

echo ""
echo "[Step 2] Analyzing available resources..."
kubectl top nodes || echo "Note: Metrics server not deployed; querying allocatable resources via node status:"
kubectl get nodes -o custom-columns=NAME:.metadata.name,CPU-ALLOCATABLE:.status.allocatable.cpu,MEM-ALLOCATABLE:.status.allocatable.memory,PODS-ALLOCATABLE:.status.allocatable.pods

echo ""
echo "[Step 3] Applying Deployment (6 replicas)..."
kubectl apply -f deployment.yaml
kubectl rollout status deployment/resource-demo --timeout=60s

echo ""
echo "[Step 4] Analyzing Pod Scheduling (6 replicas)..."
kubectl get pods -l app=resource-demo -o wide
echo "Distribution across nodes:"
kubectl get pods -l app=resource-demo -o custom-columns=NAME:.metadata.name,NODE:.spec.nodeName,IP:.status.podIP

echo ""
echo "[Step 5] Analyzing Resource Allocation..."
kubectl describe nodes | grep -A 8 -E 'Non-terminated Pods:|Allocated resources:' || true

echo ""
echo "[Step 6] Scaling to 12 Replicas..."
kubectl scale deployment resource-demo --replicas=12
kubectl rollout status deployment/resource-demo --timeout=60s
echo "Updated distribution across nodes (12 replicas):"
kubectl get pods -l app=resource-demo -o wide --sort-by=.spec.nodeName

echo ""
echo "[Step 7] Creating NodePort Service for load balancing..."
kubectl apply -f service.yaml

echo ""
echo "[Step 8] Verifying load-balancing endpoints..."
kubectl get service nginx-service
kubectl get endpoints nginx-service
kubectl get endpointslices -l kubernetes.io/service-name=nginx-service

echo ""
echo "[Step 9] Testing the application via NodePort 30080..."
NODE_IP=$(kubectl get node kind-worker -o jsonpath='{.status.addresses[?(@.type=="InternalIP")].address}')
echo "Worker Node IP: ${NODE_IP}"
# Allow brief moment for kube-proxy iptables synchronization
for attempt in {1..10}; do
  if docker exec kind-control-plane curl -sI "http://${NODE_IP}:30080" | grep -q "200 OK"; then
    echo "Successfully received HTTP 200 OK from NodePort 30080 on attempt ${attempt}!"
    docker exec kind-control-plane curl -sI "http://${NODE_IP}:30080" | head -n 5
    break
  fi
  sleep 1
done

echo ""
echo "[Step 10] Observing resource utilization after scaling..."
kubectl describe nodes | grep -A 8 'Allocated resources:' || true

echo ""
echo "[Step 11] Practical Extension: Testing Resource-Based Scheduling Constraints..."
kubectl apply -f cpu-overcommit.yaml
sleep 3
kubectl get pods -l app=cpu-overcommit -o wide
kubectl describe pod -l app=cpu-overcommit | grep -A 4 -E 'Events:' || true
kubectl delete deployment cpu-overcommit --ignore-not-found

echo ""
echo "[Cleanup] Cleaning up resources..."
kubectl delete service nginx-service --ignore-not-found
kubectl delete deployment resource-demo --ignore-not-found

echo ""
echo "=========================================================="
echo "Experiment completed successfully. All outputs recorded."
echo "=========================================================="
