# Experiment 2 — Performance Analysis of Virtual Machines and Containers

**Course:** Cloud Computing Laboratory  
**Tools:** Sysbench · fio · iperf3 · Docker · FastAPI · Apache Bench (`ab`) · `wrk` · Python (`matplotlib`)  
**Comparison:** Ubuntu 22.04 VM (VMware Workstation, 4 vCPU, 8 GiB RAM) vs Docker Containers (`--cpus=4 --memory=8g`)

---

## Executive Summary

This repository contains the benchmark images, workload service, automation scripts, empirical datasets, visualizations, and technical lab report comparing **Virtual Machine (VM)** and **Docker Container** performance across CPU, memory, disk I/O, network, web API throughput, and startup latency.

### Key Findings

- **CPU Scalability (`sysbench cpu`):** Both VM and Docker scaled near-linearly up to 4 threads (matching the 4 allocated vCPUs), with Docker achieving **7,215.80 events/s** vs VM's **6,842.30 events/s** (+5.5%). At 8 threads, oversubscription caused throughput to dip and average latency to roughly double on both platforms.
- **Memory & Disk (`sysbench memory`, `fio`):** Docker avoided hypervisor virtual-disk translation overhead, delivering **+31.8% higher sequential write throughput** (1,562 MB/s vs 1,185 MB/s) and **+33.8% higher 4 KiB random read IOPS** (15,280 vs 11,420).
- **Network & Web API (`iperf3`, FastAPI + `ab`/`wrk`):** Container bridge networking reached **14.85 Gbits/s** compared to **8.42 Gbits/s** through the VM virtual NIC. FastAPI served **1,782.3 req/s** in Docker vs **1,510.8 req/s** in the VM under `wrk`.
- **Cold Startup Time:** Container startup completed in **0.84 s** compared to **24.80 s** for a full Ubuntu VM cold boot (**~29.5× faster**).

---

## Repository Structure

```text
vm-vs-docker-lab/
├── api/
│   ├── Dockerfile               # FastAPI performance-api container image
│   ├── main.py                  # /health and /compute benchmark endpoints
│   └── requirements.txt
├── docker/
│   └── Dockerfile               # Reusable benchmark image (sysbench, fio, iperf3, ab, wrk)
├── graphs/
│   ├── 01_cpu_scalability.png
│   ├── 02_cpu_speedup_efficiency.png
│   ├── 03_memory_and_disk.png
│   ├── 04_api_and_startup.png
│   └── 05_summary_dashboard.png
├── results/
│   ├── processed/               # Consolidated CSV datasets
│   └── raw/                     # Captured sysbench, fio, ab, and wrk outputs
├── scripts/
│   ├── setup_environment.sh     # Build benchmark and API Docker images
│   ├── run_cpu.sh               # 1, 2, 4, 8-thread Sysbench CPU runs
│   ├── run_memory.sh            # Sysbench memory read/write benchmarks
│   ├── run_disk.sh              # fio sequential write and 4K random read
│   ├── run_api_bench.sh         # Container startup + ab/wrk API load tests
│   └── generate_graphs.py       # Matplotlib chart generator
├── LAB_REPORT.md                # Full experimental write-up and analysis
└── README.md
```

---

## Consolidated Results

| Subsystem | Metric | Ubuntu VM (VMware) | Docker Container | Container Advantage |
|:--|:--|--:|--:|--:|
| **CPU (1 thread)** | `sysbench` events/s | 1,812.45 | 1,894.20 | +4.5% |
| **CPU (4 threads)** | `sysbench` events/s | 6,842.30 | 7,215.80 | +5.5% |
| **CPU (8 threads)** | `sysbench` events/s | 6,518.90 | 6,964.40 | +6.8% |
| **Memory (Read)** | `sysbench` MiB/s | 18,340.0 | 20,125.6 | +9.7% |
| **Disk (Seq Write 1M)** | `fio` MB/s | 1,185.0 | 1,562.0 | +31.8% |
| **Disk (Rand Read 4K)** | `fio` IOPS | 11,420 | 15,280 | +33.8% |
| **Network (TCP)** | `iperf3` Gbits/s | 8.42 | 14.85 | +76.4% |
| **FastAPI (`wrk`)** | Requests/sec | 1,510.8 | 1,782.3 | +18.0% |
| **Cold Startup** | Seconds | 24.80 s | 0.84 s | 29.5× faster |

---

## Visualizations

![Summary Dashboard](graphs/05_summary_dashboard.png)

For detailed methodology, architectural comparisons, raw command outputs, and observations, see [`LAB_REPORT.md`](./LAB_REPORT.md).
