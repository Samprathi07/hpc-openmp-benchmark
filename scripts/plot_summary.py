#!/usr/bin/env python3
import argparse
import csv
from collections import defaultdict
import matplotlib.pyplot as plt

def main():
    ap = argparse.ArgumentParser(description="Plot benchmark summary CSV")
    ap.add_argument("summary_csv", help="Input summary CSV")
    ap.add_argument("--out", default="plots/summary_plot.png", help="Output plot image")
    args = ap.parse_args()

    data = defaultdict(lambda: {"threads": [], "manual": [], "atomic": [], "serial": []})

    with open(args.summary_csv) as f:
        r = csv.DictReader(f)
        for row in r:
            sched = row["omp_schedule"]
            threads = int(row["omp_num_threads"])

            data[sched]["threads"].append(threads)
            data[sched]["serial"].append(float(row["serial_mean"]))
            data[sched]["atomic"].append(float(row["atomic_mean"]))
            data[sched]["manual"].append(float(row["manual_mean"]))

    plt.figure()
    for sched, vals in data.items():
        sorted_pairs = sorted(zip(vals["threads"], vals["manual"]))
        threads, manual = zip(*sorted_pairs)

        plt.plot(threads, manual, marker='o', label=f"Manual ({sched})")

    plt.xlabel("Threads")
    plt.ylabel("Time (sec)")
    plt.title("OpenMP Manual Reduction Performance")
    plt.legend()
    plt.grid(True)

    plt.savefig(args.out, dpi=300, bbox_inches="tight")
    print(f"✅ Plot saved → {args.out}")

if __name__ == "__main__":
    main()
