#!/usr/bin/env bash
set -euo pipefail

OUT_DIR="./results/raw/api"
mkdir -p "$OUT_DIR"

echo "Measuring container cold startup time..."
START_TS=$(date +%s%N)
CID=$(docker run -d -p 8000:8000 --name perf-api-test performance-api)
until curl -sf http://localhost:8000/health >/dev/null 2>&1; do
  sleep 0.05
done
END_TS=$(date +%s%N)
echo "Container startup_ms=$(( (END_TS - START_TS) / 1000000 ))" > "${OUT_DIR}/container_startup.txt"

echo "Benchmarking Container FastAPI with Apache Bench (ab) and wrk..."
ab -n 5000 -c 50 http://localhost:8000/health > "${OUT_DIR}/container_ab.txt"
wrk -t4 -c100 -d15s http://localhost:8000/health > "${OUT_DIR}/container_wrk.txt"

docker rm -f "$CID" >/dev/null
echo "API benchmarks saved to ${OUT_DIR}"
