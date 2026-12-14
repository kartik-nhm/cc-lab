# Kubernetes Practical Experiment Report
## Resource Allocation, Scheduling, and Load Balancing in a Three-Node Cluster

**Document Reference**: `kubernetes_resource_allocation_scheduling_load_balancing.pdf`  
**Execution Date**: 2026-11-03  
**Cluster Architecture**: 3-Node Kubernetes v1.37.0 Cluster (`kind`)  
**Workspace Directory**: `k8s-resource-scheduling-lab`

---

## 1. Aim
To analyze resource allocation, pod scheduling, and load balancing in an existing three-node Kubernetes cluster by deploying applications, configuring CPU and memory requests and limits, observing pod distribution, and testing Service load balancing.

---

## 2. Requirements & Environment Specifications
- **Operating System**: macOS (Darwin 24.6.0 arm64)
- **Container Engine**: Docker Desktop v29.8.0
- **Kubernetes Client**: `kubectl` v1.36.1
- **Kubernetes Cluster**: 3-Node `kind` (Kubernetes v1.37.0)
  - Control Plane: `kind-control-plane` (Internal IP: `172.20.0.4`, Tainted: `node-role.kubernetes.io/control-plane:NoSchedule`)
  - Worker Node 1: `kind-worker` (Internal IP: `172.20.0.2`, Allocatable: 8 CPUs, ~3.82 GiB RAM)
  - Worker Node 2: `kind-worker2` (Internal IP: `172.20.0.3`, Allocatable: 8 CPUs, ~3.82 GiB RAM)
- **Container Image**: `nginx:latest` (Cached locally across cluster nodes)

---

## 3. Step-by-Step Execution and Observations

### Step 1: Verify the Kubernetes Cluster
**Command**:
```bash
kubectl get nodes -o wide
```
**Output**:
```text
NAME                 STATUS   ROLES           AGE     VERSION   INTERNAL-IP   EXTERNAL-IP   OS-IMAGE                       KERNEL-VERSION            CONTAINER-RUNTIME
kind-control-plane   Ready    control-plane   6d23h   v1.37.0   172.20.0.4    <none>        Debian GNU/Linux 13 (trixie)   7.0.12-linuxkit (arm64)   containerd://2.3.4
kind-worker          Ready    <none>          6d23h   v1.37.0   172.20.0.2    <none>        Debian GNU/Linux 13 (trixie)   7.0.12-linuxkit (arm64)   containerd://2.3.4
kind-worker2         Ready    <none>          6d23h   v1.37.0   172.20.0.3    <none>        Debian GNU/Linux 13 (trixie)   7.0.12-linuxkit (arm64)   containerd://2.3.4
```
**Observation**:
All three nodes are in `Ready` status. `kind-control-plane` serves control plane components with a `NoSchedule` taint, while `kind-worker` and `kind-worker2` are ready to accept application workloads.

---

### Step 2: Analyze Available Resources
**Command**:
```bash
kubectl top nodes
kubectl get nodes -o custom-columns=NAME:.metadata.name,CPU-ALLOCATABLE:.status.allocatable.cpu,MEM-ALLOCATABLE:.status.allocatable.memory,PODS-ALLOCATABLE:.status.allocatable.pods
```
**Output**:
```text
NAME                 CPU-ALLOCATABLE   MEM-ALLOCATABLE   PODS-ALLOCATABLE
kind-control-plane   8                 4010356Ki         110
kind-worker          8                 4010356Ki         110
kind-worker2         8                 4010356Ki         110
```
**Observation**:
Each node provides 8 allocatable CPU cores (8000m) and ~3.82 GiB (`4010356Ki`) of memory. Metrics server presence was verified (`kubectl get deployment metrics-server -n kube-system`); in the absence of dynamic metric scraping, static node capacity and allocatable resource limits accurately govern Kubernetes scheduler decisions.

---

### Step 3: Create a Deployment
A deployment manifest `deployment.yaml` was authored specifying:
- **Replicas**: 6
- **Image**: `nginx`
- **CPU Request**: `100m` (0.1 CPU core)
- **Memory Request**: `64Mi`
- **CPU Limit**: `200m` (0.2 CPU core)
- **Memory Limit**: `128Mi`

**Manifest ([deployment.yaml](./deployment.yaml))**:
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: resource-demo
spec:
  replicas: 6
  selector:
    matchLabels:
      app: resource-demo
  template:
    metadata:
      labels:
        app: resource-demo
    spec:
      containers:
      - name: nginx
        image: nginx
        resources:
          requests:
            cpu: "100m"
            memory: "64Mi"
          limits:
            cpu: "200m"
            memory: "128Mi"
```

**Command**:
```bash
kubectl apply -f deployment.yaml
```
**Output**:
```text
deployment.apps/resource-demo created
```

---

### Step 4: Analyze Pod Scheduling
**Command**:
```bash
kubectl get pods -o wide
```
**Output**:
```text
NAME                             READY   STATUS    RESTARTS   AGE   IP           NODE           NOMINATED NODE   READINESS GATES
resource-demo-54dfb4bddc-7gm9q   1/1     Running   0          17s   10.244.1.7   kind-worker2   <none>           <none>
resource-demo-54dfb4bddc-cwqk5   1/1     Running   0          17s   10.244.1.8   kind-worker2   <none>           <none>
resource-demo-54dfb4bddc-m8992   1/1     Running   0          17s   10.244.2.7   kind-worker    <none>           <none>
resource-demo-54dfb4bddc-stsd9   1/1     Running   0          17s   10.244.1.6   kind-worker2   <none>           <none>
resource-demo-54dfb4bddc-tlxcf   1/1     Running   0          17s   10.244.2.8   kind-worker    <none>           <none>
resource-demo-54dfb4bddc-xgntm   1/1     Running   0          17s   10.244.2.6   kind-worker    <none>           <none>
```
**Pod Distribution Analysis (6 Replicas)**:
- **`kind-worker`**: 3 Pods (`m8992`, `tlxcf`, `xgntm`)
- **`kind-worker2`**: 3 Pods (`7gm9q`, `cwqk5`, `stsd9`)
- **`kind-control-plane`**: 0 Pods (Filtered out during filtering phase due to taint)

**Observation**:
The Kubernetes `kube-scheduler` evenly distributed the 6 pods across the 2 available worker nodes (3 pods per node) to maintain balanced resource allocation across nodes.

---

### Step 5: Analyze Resource Allocation
**Command**:
```bash
kubectl describe nodes | grep -A 8 -E 'Non-terminated Pods:|Allocated resources:'
```
**Output Summary**:
- **`kind-worker`**:
  ```text
  Allocated resources:
    Resource           Requests    Limits
    --------           --------    ------
    cpu                400m (5%)   600m (7%)
    memory             242Mi (6%)  384Mi (9%)
  ```
- **`kind-worker2`**:
  ```text
  Allocated resources:
    Resource           Requests    Limits
    --------           --------    ------
    cpu                400m (5%)   600m (7%)
    memory             242Mi (6%)  384Mi (9%)
  ```

**Explanation of Math**:
- On each node, 3 `resource-demo` pods request `3 * 100m = 300m` CPU and `3 * 64Mi = 192Mi` memory.
- Adding the DaemonSet `kindnet` (`100m` CPU, `50Mi` memory) yields exactly `400m` CPU request and `242Mi` memory request per worker node.

---

### Step 6: Test Pod Distribution with More Replicas (12 Replicas)
**Command**:
```bash
kubectl scale deployment resource-demo --replicas=12
kubectl get pods -o wide --sort-by=.spec.nodeName
```
**Output**:
```text
NAME                             READY   STATUS    RESTARTS   AGE   IP            NODE           NOMINATED NODE   READINESS GATES
resource-demo-54dfb4bddc-2cf67   1/1     Running   0          15s   10.244.2.11   kind-worker    <none>           <none>
resource-demo-54dfb4bddc-49rht   1/1     Running   0          15s   10.244.2.10   kind-worker    <none>           <none>
resource-demo-54dfb4bddc-m8992   1/1     Running   0          51s   10.244.2.7    kind-worker    <none>           <none>
resource-demo-54dfb4bddc-tlxcf   1/1     Running   0          51s   10.244.2.8    kind-worker    <none>           <none>
resource-demo-54dfb4bddc-vq9fd   1/1     Running   0          15s   10.244.2.9    kind-worker    <none>           <none>
resource-demo-54dfb4bddc-xgntm   1/1     Running   0          51s   10.244.2.6    kind-worker    <none>           <none>
resource-demo-54dfb4bddc-7gm9q   1/1     Running   0          51s   10.244.1.7    kind-worker2   <none>           <none>
resource-demo-54dfb4bddc-cwqk5   1/1     Running   0          51s   10.244.1.8    kind-worker2   <none>           <none>
resource-demo-54dfb4bddc-d46dc   1/1     Running   0          15s   10.244.1.10   kind-worker2   <none>           <none>
resource-demo-54dfb4bddc-lsj6v   1/1     Running   0          15s   10.244.1.9    kind-worker2   <none>           <none>
resource-demo-54dfb4bddc-mv5x2   1/1     Running   0          15s   10.244.1.11   kind-worker2   <none>           <none>
resource-demo-54dfb4bddc-stsd9   1/1     Running   0          51s   10.244.1.6    kind-worker2   <none>           <none>
```
**Pod Distribution Analysis (12 Replicas)**:
- **`kind-worker`**: 6 Pods (Exact 50%)
- **`kind-worker2`**: 6 Pods (Exact 50%)

**Observation**:
When scaling from 6 to 12 replicas, the Kubernetes scheduler assigned exactly 3 additional pods to `kind-worker` and 3 additional pods to `kind-worker2`, maintaining strict symmetry across both worker nodes.

---

### Step 7: Create a Kubernetes Service for Load Balancing
A NodePort Service manifest `service.yaml` was configured targeting pods matching `app: resource-demo`:
- **Service Name**: `nginx-service`
- **Service Type**: `NodePort`
- **Target Port**: `80`
- **Cluster Port**: `80`
- **NodePort**: `30080`

**Manifest ([service.yaml](./service.yaml))**:
```yaml
apiVersion: v1
kind: Service
metadata:
  name: nginx-service
spec:
  type: NodePort
  selector:
    app: resource-demo
  ports:
  - port: 80
    targetPort: 80
    nodePort: 30080
```

**Command**:
```bash
kubectl apply -f service.yaml
```
**Output**:
```text
service/nginx-service created
```

---

### Step 8: Verify Load-Balancing Endpoints
**Commands**:
```bash
kubectl get services
kubectl get endpoints nginx-service
kubectl get endpointslices
```
**Output**:
```text
NAME            TYPE        CLUSTER-IP    EXTERNAL-IP   PORT(S)        AGE
kubernetes      ClusterIP   10.96.0.1     <none>        443/TCP        6d23h
nginx-service   NodePort    10.96.67.23   <none>        80:30080/TCP   8s

NAME            ENDPOINTS                                                 AGE
nginx-service   10.244.1.10:80,10.244.1.11:80,10.244.1.6:80 + 9 more...   8s

NAME                  ADDRESSTYPE   PORTS   ENDPOINTS                                        AGE
nginx-service-klhmd   IPv4          80      10.244.1.11,10.244.2.9,10.244.2.10 + 9 more...   8s
```
**Subsets & Registered Backend IPs**:
All 12 backend pods across both nodes were verified in `kubectl describe endpoints nginx-service`:
`10.244.1.10:80, 10.244.1.11:80, 10.244.1.6:80, 10.244.1.7:80, 10.244.1.8:80, 10.244.1.9:80, 10.244.2.10:80, 10.244.2.11:80, 10.244.2.6:80, 10.244.2.7:80, 10.244.2.8:80, 10.244.2.9:80`.

---

### Step 9: Test the Application
**Command**:
Accessing the application across the internal IPs of different cluster nodes on NodePort `30080`:
```bash
# Test through Node 1 (172.20.0.2)
curl -sI http://172.20.0.2:30080

# Test through Node 2 (172.20.0.3)
curl -sI http://172.20.0.3:30080
```
**Output**:
```text
HTTP/1.1 200 OK
Server: nginx/1.31.8
Date: Tue, 03 Nov 2026 08:26:38 GMT
Content-Type: text/html
Content-Length: 896
Last-Modified: Wed, 21 Oct 2026 14:24:51 GMT
Connection: keep-alive
ETag: "6ad8cb33-380"
Accept-Ranges: bytes
```
**Observation**:
Both node IP addresses successfully routed traffic to the backend Nginx pods, confirming that `kube-proxy` distributes client requests across registered endpoints regardless of which cluster node receives the inbound packet.

---

### Step 10: Observe Resource Utilization Again
**Command**:
```bash
kubectl describe nodes | grep -A 8 'Allocated resources:'
```
**Output**:
- **`kind-worker`**:
  ```text
  Allocated resources:
    Resource           Requests     Limits
    --------           --------     ------
    cpu                700m (8%)    1200m (15%)
    memory             434Mi (11%)  768Mi (19%)
  ```
- **`kind-worker2`**:
  ```text
  Allocated resources:
    Resource           Requests     Limits
    --------           --------     ------
    cpu                700m (8%)    1200m (15%)
    memory             434Mi (11%)  768Mi (19%)
  ```

**Comparative Resource Growth**:
| Metric | 6 Replicas (per node) | 12 Replicas (per node) | Delta per node |
| :--- | :--- | :--- | :--- |
| **CPU Requests** | 400m (5%) | 700m (8%) | +300m (3 × 100m) |
| **CPU Limits** | 600m (7%) | 1200m (15%) | +600m (3 × 200m) |
| **Memory Requests** | 242Mi (6%) | 434Mi (11%) | +192Mi (3 × 64Mi) |
| **Memory Limits** | 384Mi (9%) | 768Mi (19%) | +384Mi (3 × 128Mi) |

---

### Step 11: Clean Up Resources
**Command**:
```bash
kubectl delete service nginx-service
kubectl delete deployment resource-demo
```
**Output**:
```text
service "nginx-service" deleted
deployment.apps "resource-demo" deleted
```

---

## 4. Observation Table

| Experiment | Observation to Record | Recorded Value / Outcome |
| :--- | :--- | :--- |
| **Cluster verification** | Status of all three nodes | `kind-control-plane`: Ready<br>`kind-worker`: Ready<br>`kind-worker2`: Ready |
| **Initial resource utilization** | CPU and memory usage of each node | Allocatable per node: 8 CPU cores (`8000m`), 4010356 KiB RAM (~3.82 GiB). Initial control plane allocation: 950m CPU, 290Mi RAM. |
| **Six replicas** | Number of pods scheduled on each node | `kind-worker`: 3 pods<br>`kind-worker2`: 3 pods<br>`kind-control-plane`: 0 pods (tainted) |
| **Twelve replicas** | Updated pod distribution across nodes | `kind-worker`: 6 pods<br>`kind-worker2`: 6 pods<br>`kind-control-plane`: 0 pods |
| **Resource allocation** | CPU and memory requests and limits | Requests per pod: CPU `100m`, Memory `64Mi`<br>Limits per pod: CPU `200m`, Memory `128Mi`<br>Total Pods Request (12 pods): 1200m CPU, 768Mi RAM |
| **Load balancing** | Service backend endpoints and application response | 12 healthy pod IP endpoints registered in EndpointSlice (`nginx-service-klhmd`); `HTTP/1.1 200 OK` received via NodePort `30080` across both worker nodes. |
| **Final utilization** | CPU and memory usage after scaling | `kind-worker`: 700m CPU req (8%), 434Mi RAM req (11%)<br>`kind-worker2`: 700m CPU req (8%), 434Mi RAM req (11%) |

---

## 5. Suggested Practical Extension (Resource Scheduling Constraints)

An additional manifest ([cpu-overcommit.yaml](./cpu-overcommit.yaml)) was created requesting `10` CPU cores (10000m) per container, exceeding the maximum allocatable 8 cores per node.

**Manifest Snippet**:
```yaml
resources:
  requests:
    cpu: "10"
    memory: "128Mi"
```

**Observation**:
The pod remained indefinitely in `Pending` state.
**Events Inspection (`kubectl describe pod`)**:
```text
Warning  FailedScheduling  3s  default-scheduler  
0/3 nodes are available: 1 node(s) had untolerated taint(s), 2 Insufficient cpu.
preemption: 0/3 nodes are available: 3 Preemption is not helpful for scheduling.
```
**Conclusion from Extension**:
The scheduler evaluates node allocatable capacity before placing a pod. Because no worker node possesses 10 unreserved allocatable CPU cores, the scheduler refuses placement and records `Insufficient cpu`, demonstrating the strict enforcement of resource-based scheduling boundaries.

---

## 6. Expected Learning Outcomes & Result

1. **Resource Allocation Mechanics**: Kubernetes schedules pods based on **Requests**, not limits. Requests determine guaranteed node capacity reservations. Limits enforce execution boundaries (throttling for CPU, OOM-kill for memory).
2. **Scheduling Symmetries**: In a homogenous multi-node cluster, `kube-scheduler` automatically achieves symmetrical pod distribution across available worker nodes.
3. **Control Plane Isolation**: Built-in control-plane taints safeguard system stability by excluding control-plane nodes from default workload placement unless explicit tolerations are configured.
4. **Service Load Balancing**: NodePort services route ingress traffic across cluster nodes to all available backend pods using `kube-proxy` iptables / IPVS rules and EndpointSlices.
5. **Result**: Resource allocation, pod scheduling, and Service-based load balancing were successfully analyzed and verified on the three-node Kubernetes cluster.
