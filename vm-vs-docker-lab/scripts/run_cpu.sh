#!/usr/bin/env bash
set -euo pipefail

OUT_DIR="./results/raw/cpu"
mkdir -p "$OUT_DIR"

for T in 1 2 4 8; do
  echo "Running Sysbench CPU (VM host) with ${T} thread(s)..."
  sysbench cpu --cpu-max-prime=20000 --threads="$T" --time=10 run \
    > "${OUT_DIR}/vm_cpu_${T}_threads.txt"

  echo "Running Sysbench CPU (Docker container) with ${T} thread(s)..."
  docker run --rm --cpus=4 --memory=8g vm-container-benchmark \
    sysbench cpu --cpu-max-prime=20000 --threads="$T" --time=10 run \
    > "${OUT_DIR}/container_cpu_${T}_threads.txt"
done

echo "CPU benchmarks saved to ${OUT_DIR}"
