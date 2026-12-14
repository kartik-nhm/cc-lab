#!/usr/bin/env bash
set -euo pipefail

OUT_DIR="./results/raw/memory"
mkdir -p "$OUT_DIR"

for OP in write read; do
  echo "Running Sysbench Memory (${OP}) on VM..."
  sysbench memory --memory-block-size=1M --memory-total-size=10G --memory-oper="$OP" run \
    > "${OUT_DIR}/vm_memory_${OP}.txt"

  echo "Running Sysbench Memory (${OP}) in Docker container..."
  docker run --rm --cpus=4 --memory=8g vm-container-benchmark \
    sysbench memory --memory-block-size=1M --memory-total-size=10G --memory-oper="$OP" run \
    > "${OUT_DIR}/container_memory_${OP}.txt"
done

echo "Memory benchmarks saved to ${OUT_DIR}"
