#!/usr/bin/env python3
import argparse
import csv
from collections import defaultdict
import matplotlib.pyplot as plt

def main():
    ap = argparse.ArgumentParser(description="Plot speedup from summary CSV (manual_mean)")
    ap.add_argument("summary_csv", help="Input summary CSV (results/summary_*.csv)")
    ap.add_argument("--out", default="plots/speedup_plot.png", help="Output plot image")
    args = ap.parse_args()

    # data[sched] = list of (threads, manual_mean)
    data = defaultdict(list)

    with open(args.summary_csv) as f:
        r = csv.DictReader(f)
        for row in r:
            sched = row["omp_schedule"]
            t = int(row["omp_num_threads"])
            manual = float(row["manual_mean"])
            data[sched].append((t, manual))

    plt.figure()

    for sched, pairs in data.items():
        pairs = sorted(pairs, key=lambda x: x[0])
        # baseline = manual time at 1 thread
        base = None
        for t, m in pairs:
            if t == 1:
                base = m
                break
        if base is None:
            # if no 1-thread row exists, skip this schedule
            continue

        threads = [t for t, _ in pairs]
        speedup = [base / m for _, m in pairs]

        plt.plot(threads, speedup, marker="o", label=sched)

    plt.xlabel("Threads")
    plt.ylabel("Speedup (T1 / Tp)")
    plt.title("OpenMP Manual Reduction Speedup")
    plt.legend()
    plt.grid(True)

    plt.savefig(args.out, dpi=300, bbox_inches="tight")
    print(f"✅ Speedup plot saved → {args.out}")

if __name__ == "__main__":
    main()
