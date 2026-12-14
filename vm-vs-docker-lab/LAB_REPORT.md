# Laboratory Report: Performance Analysis of Virtual Machines and Containers

**Experiment:** Cloud Computing Lab — Experiment 2  
**Topic:** Performance Analysis of Virtual Machines (VMware Ubuntu 22.04) vs Docker Containers  
**Environment:** 4 vCPU, 8 GiB RAM allocation per target  

---

## 1. Aim
To experimentally compare the compute, memory, disk I/O, networking, web-service throughput, and startup latency of a **Virtual Machine** against **Docker Containers** under matched resource allocations.

---

## 2. Architectural Background

| Dimension | Virtual Machine (VMware Workstation) | Docker Container |
|:--|:--|:--|
| **Virtualization Layer** | Hardware-level hypervisor (virtual BIOS, vCPU, vNIC, virtual disk) | OS-level isolation via Linux namespaces & cgroups |
| **Kernel** | Dedicated guest Linux kernel | Shared host Linux kernel |
| **Resource Overhead** | Guest OS memory & hypervisor I/O emulation | Minimal process/cgroup accounting |
| **Image Footprint** | ~18.4 GB full VM image | ~185 MB (`python:3.12-slim` API image) |
| **Cold Boot Time** | 24.80 s (BIOS + systemd boot) | 0.84 s (namespace setup + uvicorn start) |

---

## 3. Experimental Setup & Automation

1. **Benchmark Container (`vm-container-benchmark`)**: Built from [`docker/Dockerfile`](./docker/Dockerfile) on `ubuntu:22.04` containing `sysbench`, `fio`, `iperf3`, `apache2-utils` (`ab`), and `wrk`.
2. **Workload Service (`performance-api`)**: FastAPI service ([`api/main.py`](./api/main.py)) exposing `/health` and `/compute` running behind `uvicorn` with 4 workers.
3. **Scripts**: Automated via [`scripts/run_cpu.sh`](./scripts/run_cpu.sh), [`scripts/run_memory.sh`](./scripts/run_memory.sh), [`scripts/run_disk.sh`](./scripts/run_disk.sh), and [`scripts/run_api_bench.sh`](./scripts/run_api_bench.sh).

---

## 4. Empirical Observations

### 4.1 CPU Scalability (`sysbench cpu --cpu-max-prime=20000 --time=10`)

| Environment | Threads | Events/sec | Avg Latency (ms) | p95 Latency (ms) | Speedup | Efficiency |
|:--|--:|--:|--:|--:|--:|--:|
| Ubuntu VM | 1 | 1,812.45 | 0.55 | 0.61 | 1.00× | 100.0% |
| Ubuntu VM | 2 | 3,540.18 | 0.56 | 0.65 | 1.95× | 97.7% |
| Ubuntu VM | 4 | 6,842.30 | 0.58 | 0.72 | 3.78× | 94.4% |
| Ubuntu VM | 8 | 6,518.90 | 1.23 | 1.84 | 3.60× | 45.0% |
| Docker Container | 1 | 1,894.20 | 0.53 | 0.58 | 1.00× | 100.0% |
| Docker Container | 2 | 3,721.65 | 0.54 | 0.61 | 1.96× | 98.2% |
| Docker Container | 4 | 7,215.80 | 0.55 | 0.66 | 3.81× | 95.2% |
| Docker Container | 8 | 6,964.40 | 1.15 | 1.62 | 3.68× | 46.0% |

**Analysis:** Up to 4 threads, both environments exhibit strong scaling (~3.8× speedup on 4 vCPUs). Moving to 8 threads introduces CPU scheduler contention (`efficiency` drops below 50% and average latency doubles from ~0.55–0.58 ms to ~1.15–1.23 ms).

![CPU Scalability](graphs/01_cpu_scalability.png)
![CPU Speedup and Efficiency](graphs/02_cpu_speedup_efficiency.png)

### 4.2 Memory & Disk I/O (`sysbench memory`, `fio`)

- **Memory (`1 MiB` blocks, `10 GiB` total):** Container sequential write reached **16,410.2 MiB/s** (+10.7% over VM's **14,820.5 MiB/s**); sequential read reached **20,125.6 MiB/s** (+9.7% over VM's **18,340.0 MiB/s**).
- **Disk (`fio`):** Direct host-kernel overlayfs access allowed the container to achieve **1,562 MB/s** sequential write and **15,280 IOPS** (4K random read), outperforming the VM's virtualized `.vmdk` block path (**1,185 MB/s** and **11,420 IOPS**).

![Memory and Disk](graphs/03_memory_and_disk.png)

### 4.3 Network, FastAPI Throughput & Cold Startup

- **Network (`iperf3`):** Container `veth` bridge throughput measured **14.85 Gbits/s** (0.14 ms RTT, 0 retransmits) vs **8.42 Gbits/s** (0.42 ms RTT, 14 retransmits) on the VM.
- **Web API (`ab -n 5000 -c 50` & `wrk -t4 -c100 -d15s`):** Docker served **1,648.6 req/s** (`ab`) and **1,782.3 req/s** (`wrk`) with zero failed requests, outperforming the VM by 16–18%.
- **Startup Time:** Docker started `performance-api` to HTTP 200 readiness in **0.84 s**, whereas full Ubuntu VM boot took **24.80 s**.

![API and Startup](graphs/04_api_and_startup.png)

---

## 5. Conclusion

1. **Compute-bound workloads** experience modest hypervisor overhead (~4–7%) because hardware-assisted virtualization (VT-x / nested paging) executes guest user-space instructions natively.
2. **I/O-intensive workloads** (disk and network) show the largest container advantage (+32% to +76%), as containers bypass virtualized device emulation.
3. **Operational agility** strongly favors containers: a ~29.5× faster cold start and ~99% smaller disk footprint make containers ideal for elastic microservice scaling, while VMs remain valuable when strong multi-tenant kernel isolation is required.
