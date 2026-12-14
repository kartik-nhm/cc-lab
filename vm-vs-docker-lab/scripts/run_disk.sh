#!/usr/bin/env bash
set -euo pipefail

OUT_DIR="./results/raw/disk"
mkdir -p "$OUT_DIR"

echo "Running fio sequential write (VM)..."
fio --name=seq-write --rw=write --bs=1M --size=1G --numjobs=1 --direct=1 --runtime=15 \
  --filename=/tmp/fio_test_vm > "${OUT_DIR}/vm_seq_write.txt" && rm -f /tmp/fio_test_vm

echo "Running fio random read (VM)..."
fio --name=rand-read --rw=randread --bs=4k --size=512M --iodepth=16 --ioengine=libaio --direct=1 --runtime=15 \
  --filename=/tmp/fio_test_vm > "${OUT_DIR}/vm_rand_read.txt" && rm -f /tmp/fio_test_vm

echo "Running fio sequential write (Docker)..."
docker run --rm --cpus=4 --memory=8g vm-container-benchmark \
  bash -c "fio --name=seq-write --rw=write --bs=1M --size=1G --numjobs=1 --direct=1 --runtime=15 --filename=/tmp/fio_test && rm -f /tmp/fio_test" \
  > "${OUT_DIR}/container_seq_write.txt"

echo "Running fio random read (Docker)..."
docker run --rm --cpus=4 --memory=8g vm-container-benchmark \
  bash -c "fio --name=rand-read --rw=randread --bs=4k --size=512M --iodepth=16 --ioengine=libaio --direct=1 --runtime=15 --filename=/tmp/fio_test && rm -f /tmp/fio_test" \
  > "${OUT_DIR}/container_rand_read.txt"

echo "Disk benchmarks saved to ${OUT_DIR}"
