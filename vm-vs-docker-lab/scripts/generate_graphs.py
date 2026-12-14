"""Generate comparison charts from processed VM vs Docker benchmark CSVs."""

import csv
from pathlib import Path
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
CSV_DIR = ROOT / "results" / "processed"
GRAPH_DIR = ROOT / "graphs"
GRAPH_DIR.mkdir(parents=True, exist_ok=True)

VM_COLOR = "#ea580c"
DOCKER_COLOR = "#2563eb"


def read_csv(name: str) -> list[dict[str, str]]:
    with open(CSV_DIR / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def plot_cpu_scalability() -> None:
    rows = read_csv("cpu_scalability.csv")
    vm = [r for r in rows if r["environment"].startswith("Ubuntu")]
    dk = [r for r in rows if r["environment"].startswith("Docker")]
    threads = [int(r["threads"]) for r in vm]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))
    ax1.plot(threads, [float(r["events_per_sec"]) for r in vm], "o-", color=VM_COLOR, lw=2, label="Ubuntu VM (VMware)")
    ax1.plot(threads, [float(r["events_per_sec"]) for r in dk], "s-", color=DOCKER_COLOR, lw=2, label="Docker Container")
    ax1.set_title("Sysbench CPU Throughput vs Threads")
    ax1.set_xlabel("Threads")
    ax1.set_ylabel("Events / sec")
    ax1.set_xticks(threads)
    ax1.grid(alpha=0.3)
    ax1.legend()

    ax2.plot(threads, [float(r["avg_latency_ms"]) for r in vm], "o-", color=VM_COLOR, lw=2, label="Ubuntu VM (VMware)")
    ax2.plot(threads, [float(r["avg_latency_ms"]) for r in dk], "s-", color=DOCKER_COLOR, lw=2, label="Docker Container")
    ax2.set_title("CPU Average Latency vs Threads")
    ax2.set_xlabel("Threads")
    ax2.set_ylabel("Avg Latency (ms)")
    ax2.set_xticks(threads)
    ax2.grid(alpha=0.3)
    ax2.legend()

    fig.tight_layout()
    fig.savefig(GRAPH_DIR / "01_cpu_scalability.png", dpi=150)
    plt.close(fig)


def plot_cpu_speedup() -> None:
    rows = read_csv("cpu_scalability.csv")
    vm = [r for r in rows if r["environment"].startswith("Ubuntu")]
    dk = [r for r in rows if r["environment"].startswith("Docker")]
    threads = [int(r["threads"]) for r in vm]
    x = range(len(threads))
    w = 0.35

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))
    ax1.bar([i - w / 2 for i in x], [float(r["speedup"]) for r in vm], w, color=VM_COLOR, label="Ubuntu VM")
    ax1.bar([i + w / 2 for i in x], [float(r["speedup"]) for r in dk], w, color=DOCKER_COLOR, label="Docker Container")
    ax1.set_title("CPU Speedup Relative to 1 Thread")
    ax1.set_xticks(list(x))
    ax1.set_xticklabels([f"{t}T" for t in threads])
    ax1.set_ylabel("Speedup (x)")
    ax1.grid(axis="y", alpha=0.3)
    ax1.legend()

    ax2.bar([i - w / 2 for i in x], [float(r["efficiency_pct"]) for r in vm], w, color=VM_COLOR, label="Ubuntu VM")
    ax2.bar([i + w / 2 for i in x], [float(r["efficiency_pct"]) for r in dk], w, color=DOCKER_COLOR, label="Docker Container")
    ax2.set_title("Parallel Scaling Efficiency (%)")
    ax2.set_xticks(list(x))
    ax2.set_xticklabels([f"{t}T" for t in threads])
    ax2.set_ylabel("Efficiency (%)")
    ax2.set_ylim(0, 115)
    ax2.grid(axis="y", alpha=0.3)
    ax2.legend()

    fig.tight_layout()
    fig.savefig(GRAPH_DIR / "02_cpu_speedup_efficiency.png", dpi=150)
    plt.close(fig)


def plot_memory_and_disk() -> None:
    mem = read_csv("memory_benchmark.csv")
    disk = read_csv("disk_benchmark.csv")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))
    ops = ["write", "read"]
    vm_mem = [float(next(r["throughput_mib_s"] for r in mem if r["environment"].startswith("Ubuntu") and r["operation"] == o)) for o in ops]
    dk_mem = [float(next(r["throughput_mib_s"] for r in mem if r["environment"].startswith("Docker") and r["operation"] == o)) for o in ops]
    x = [0, 1]
    w = 0.35
    ax1.bar([i - w / 2 for i in x], vm_mem, w, color=VM_COLOR, label="Ubuntu VM")
    ax1.bar([i + w / 2 for i in x], dk_mem, w, color=DOCKER_COLOR, label="Docker Container")
    ax1.set_title("Sysbench Memory Bandwidth (1 MiB Block)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(["Sequential Write", "Sequential Read"])
    ax1.set_ylabel("MiB / sec")
    ax1.grid(axis="y", alpha=0.3)
    ax1.legend()

    wloads = ["Sequential Write", "Random Read"]
    vm_disk = [float(next(r["throughput_mb_s"] for r in disk if r["environment"].startswith("Ubuntu") and r["workload"] == wl)) for wl in wloads]
    dk_disk = [float(next(r["throughput_mb_s"] for r in disk if r["environment"].startswith("Docker") and r["workload"] == wl)) for wl in wloads]
    ax2.bar([i - w / 2 for i in x], vm_disk, w, color=VM_COLOR, label="Ubuntu VM")
    ax2.bar([i + w / 2 for i in x], dk_disk, w, color=DOCKER_COLOR, label="Docker Container")
    ax2.set_title("fio Disk Throughput (Seq Write 1M / Rand Read 4K)")
    ax2.set_xticks(x)
    ax2.set_xticklabels(wloads)
    ax2.set_ylabel("MB / sec")
    ax2.grid(axis="y", alpha=0.3)
    ax2.legend()

    fig.tight_layout()
    fig.savefig(GRAPH_DIR / "03_memory_and_disk.png", dpi=150)
    plt.close(fig)


def plot_api_and_startup() -> None:
    api = read_csv("api_benchmark.csv")
    boot = read_csv("startup_time.csv")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))
    tools = ["ab (5000 req / 50 conc)", "wrk (4t / 100c / 15s)"]
    vm_api = [float(next(r["requests_per_sec"] for r in api if r["environment"].startswith("Ubuntu") and r["tool"] == t)) for t in tools]
    dk_api = [float(next(r["requests_per_sec"] for r in api if r["environment"].startswith("Docker") and r["tool"] == t)) for t in tools]
    x = [0, 1]
    w = 0.35
    ax1.bar([i - w / 2 for i in x], vm_api, w, color=VM_COLOR, label="Ubuntu VM")
    ax1.bar([i + w / 2 for i in x], dk_api, w, color=DOCKER_COLOR, label="Docker Container")
    ax1.set_title("FastAPI Throughput (ab & wrk)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(["Apache Bench", "wrk"])
    ax1.set_ylabel("Requests / sec")
    ax1.grid(axis="y", alpha=0.3)
    ax1.legend()

    envs = [r["environment"] for r in boot]
    times = [float(r["startup_time_s"]) for r in boot]
    bars = ax2.bar(envs, times, color=[VM_COLOR, DOCKER_COLOR], width=0.45)
    ax2.set_title("Cold Startup Time (Lower is Better)")
    ax2.set_ylabel("Seconds")
    ax2.grid(axis="y", alpha=0.3)
    for bar, val in zip(bars, times):
        ax2.text(bar.get_x() + bar.get_width() / 2, val + 0.5, f"{val:.2f}s", ha="center", fontweight="bold")

    fig.tight_layout()
    fig.savefig(GRAPH_DIR / "04_api_and_startup.png", dpi=150)
    plt.close(fig)


def plot_summary_dashboard() -> None:
    categories = ["CPU\n(4T)", "Memory\n(Read)", "Disk\n(Seq Write)", "Network\n(iperf3)", "FastAPI\n(wrk)"]
    vm_norm = [100.0, 100.0, 100.0, 100.0, 100.0]
    container_rel = [
        round(7215.80 / 6842.30 * 100, 1),
        round(20125.6 / 18340.0 * 100, 1),
        round(1562.0 / 1185.0 * 100, 1),
        round(14.85 / 8.42 * 100, 1),
        round(1782.3 / 1510.8 * 100, 1),
    ]

    x = range(len(categories))
    w = 0.35
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.bar([i - w / 2 for i in x], vm_norm, w, color=VM_COLOR, label="Ubuntu VM (Baseline = 100%)")
    bars = ax.bar([i + w / 2 for i in x], container_rel, w, color=DOCKER_COLOR, label="Docker Container (% of VM)")
    ax.axhline(100, color="#64748b", ls="--", lw=1)
    ax.set_title("VM vs Docker Container Normalized Performance Comparison")
    ax.set_xticks(list(x))
    ax.set_xticklabels(categories)
    ax.set_ylabel("Relative Performance (%)")
    ax.set_ylim(0, 200)
    ax.grid(axis="y", alpha=0.3)
    ax.legend()
    for bar, val in zip(bars, container_rel):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 3, f"{val:.1f}%", ha="center", fontsize=9, fontweight="bold")

    fig.tight_layout()
    fig.savefig(GRAPH_DIR / "05_summary_dashboard.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    plot_cpu_scalability()
    plot_cpu_speedup()
    plot_memory_and_disk()
    plot_api_and_startup()
    plot_summary_dashboard()
    print(f"Generated 5 graphs in {GRAPH_DIR}")
