#!/usr/bin/env python3
"""Generate report figures directly from the frozen benchmark summary CSV."""

import csv
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "results" / "raw" / "2027-01-01-openmp-stage1" / "benchmark_summary.csv"
OUTPUT = Path(__file__).resolve().parent
LABELS = {
    "perf_random": "Random (2,000,000 nnz)",
    "perf_banded": "Banded (1,799,980 nnz)",
    "perf_uneven": "Uneven rows (2,031,616 nnz)",
}
COLORS = {"perf_random": "#2563eb", "perf_banded": "#059669", "perf_uneven": "#d97706"}


def load():
    with DATA.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    result = {}
    for matrix in LABELS:
        selected = [row for row in rows if row["matrix"] == matrix and row["mode"] == "openmp"]
        result[matrix] = sorted(selected, key=lambda row: int(row["threads"]))
    return result


def save_speedup(data):
    fig, ax = plt.subplots(figsize=(8.2, 5.0), constrained_layout=True)
    for matrix, rows in data.items():
        threads = [int(row["threads"]) for row in rows]
        speedup = [float(row["speedup_vs_serial"]) for row in rows]
        ax.plot(threads, speedup, marker="o", linewidth=2, color=COLORS[matrix],
                label=LABELS[matrix])
    ax.axhline(1.0, color="#6b7280", linewidth=1, linestyle="--", label="Serial baseline")
    ax.set_xscale("log", base=2)
    ax.set_xticks([1, 2, 4, 8, 16], ["1", "2", "4", "8", "16"])
    ax.set_xlabel("OpenMP threads")
    ax.set_ylabel("Speedup vs. serial median")
    ax.set_title("CSR SpMV OpenMP speedup (higher is better)")
    ax.grid(True, alpha=0.25)
    ax.legend(frameon=False)
    fig.savefig(OUTPUT / "openmp_speedup.png", dpi=180)
    plt.close(fig)


def save_time(data):
    fig, ax = plt.subplots(figsize=(8.2, 5.0), constrained_layout=True)
    for matrix, rows in data.items():
        threads = [int(row["threads"]) for row in rows]
        times = [1000.0 * float(row["median_seconds_per_spmv"]) for row in rows]
        ax.plot(threads, times, marker="o", linewidth=2, color=COLORS[matrix],
                label=LABELS[matrix])
    ax.set_xscale("log", base=2)
    ax.set_xticks([1, 2, 4, 8, 16], ["1", "2", "4", "8", "16"])
    ax.set_xlabel("OpenMP threads")
    ax.set_ylabel("Median time per SpMV (ms)")
    ax.set_title("CSR SpMV kernel time (lower is better)")
    ax.grid(True, alpha=0.25)
    ax.legend(frameon=False)
    fig.savefig(OUTPUT / "openmp_time.png", dpi=180)
    plt.close(fig)


def main():
    data = load()
    save_speedup(data)
    save_time(data)
    print(f"Generated figures from {DATA}")


if __name__ == "__main__":
    main()
