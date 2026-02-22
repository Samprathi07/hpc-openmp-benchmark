#!/usr/bin/env python3
import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path

def mean(xs):
    return sum(xs) / len(xs) if xs else float("nan")

def stdev(xs):
    if len(xs) < 2:
        return 0.0
    m = mean(xs)
    var = sum((x - m) ** 2 for x in xs) / (len(xs) - 1)
    return math.sqrt(var)

def main():
    ap = argparse.ArgumentParser(description="Summarize bench CSV -> grouped mean/std")
    ap.add_argument("input_csv", help="Input bench CSV (results/bench_*.csv)")
    ap.add_argument("--out", default="results/summary.csv", help="Output summary CSV")
    args = ap.parse_args()

    inp = Path(args.input_csv)
    if not inp.exists():
        raise FileNotFoundError(f"Input not found: {inp}")

    groups = defaultdict(lambda: {"serial": [], "atomic": [], "manual": []})

    with inp.open() as f:
        r = csv.DictReader(f)
        for row in r:
            sched = row["omp_schedule_requested"]
            threads = int(row["omp_num_threads"])
            key = (sched, threads)

            # Convert to floats (skip missing)
            def fget(k):
                v = row.get(k, "")
                return float(v) if v not in ("", None) else None

            for col, bucket in [("serial_sec", "serial"), ("atomic_sec", "atomic"), ("manual_sec", "manual")]:
                v = fget(col)
                if v is not None:
                    groups[key][bucket].append(v)

    outp = Path(args.out)
    outp.parent.mkdir(parents=True, exist_ok=True)

    header = [
        "omp_schedule",
        "omp_num_threads",
        "serial_mean",
        "serial_std",
        "atomic_mean",
        "atomic_std",
        "manual_mean",
        "manual_std",
        "n"
    ]

    with outp.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=header)
        w.writeheader()

        for (sched, threads) in sorted(groups.keys(), key=lambda x: (x[0], x[1])):
            s = groups[(sched, threads)]
            row = {
                "omp_schedule": sched,
                "omp_num_threads": threads,
                "serial_mean": mean(s["serial"]),
                "serial_std": stdev(s["serial"]),
                "atomic_mean": mean(s["atomic"]),
                "atomic_std": stdev(s["atomic"]),
                "manual_mean": mean(s["manual"]),
                "manual_std": stdev(s["manual"]),
                "n": len(s["manual"])  # repeats count
            }
            w.writerow(row)

    print(f"✅ Wrote summary: {outp}")

if __name__ == "__main__":
    main()
