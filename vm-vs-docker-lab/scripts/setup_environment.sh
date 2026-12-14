#!/usr/bin/env bash
set -euo pipefail

echo "=== Building Reusable Benchmark Image (vm-container-benchmark) ==="
docker build -t vm-container-benchmark ./docker

echo "=== Building FastAPI Performance API Image (performance-api) ==="
docker build -t performance-api ./api

echo "=== Verifying Tool Versions ==="
docker --version
docker run --rm vm-container-benchmark sysbench --version
docker run --rm vm-container-benchmark fio --version
docker run --rm vm-container-benchmark iperf3 --version | head -n 1
