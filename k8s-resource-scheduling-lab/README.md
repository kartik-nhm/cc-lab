# Kubernetes Resource Allocation, Scheduling & Load Balancing Lab

This repository directory contains the implementation, Kubernetes manifests, automation scripts, and experimental report for the practical lab **"Analyze Resource Allocation, Scheduling, and Load Balancing in a Three-Node Cluster"** based on [`kubernetes_resource_allocation_scheduling_load_balancing.pdf`](./kubernetes_resource_allocation_scheduling_load_balancing.pdf).

## Project Structure

```
k8s-resource-scheduling-lab/
├── deployment.yaml           # Deployment manifest with CPU/memory requests and limits
├── service.yaml              # NodePort Service manifest (port 30080) for load balancing
├── cpu-overcommit.yaml       # Practical extension manifest testing CPU overcommitment
├── run_lab.sh                # Automated shell script running all 11 experimental steps
├── LAB_REPORT.md             # Detailed lab report with terminal outputs & observation table
└── README.md                 # Project documentation
```

## Quick Start

### 1. Verify Cluster Nodes
Ensure your 3-node Kubernetes cluster is active:
```bash
kubectl get nodes -o wide
```

### 2. Run the Full Experiment
Execute the automated test script:
```bash
./run_lab.sh
```

### 3. Manual Step-by-Step Execution
- **Deploy 6 Replicas**: `kubectl apply -f deployment.yaml`
- **Inspect Pod Scheduling**: `kubectl get pods -o wide`
- **Scale to 12 Replicas**: `kubectl scale deployment resource-demo --replicas=12`
- **Expose via Service**: `kubectl apply -f service.yaml`
- **Verify Endpoints**: `kubectl get endpoints nginx-service`
- **Test NodePort Traffic**: `curl http://<NODE_IP>:30080`
- **Inspect Resource Allocations**: `kubectl describe nodes`
- **Clean Up**:
  ```bash
  kubectl delete service nginx-service
  kubectl delete deployment resource-demo
  ```

For the complete results and the populated observation table, see [`LAB_REPORT.md`](./LAB_REPORT.md).
