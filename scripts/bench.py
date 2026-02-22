#!/usr/bin/env python3
import argparse
import csv
import os
import re
import subprocess
from datetime import datetime
from pathlib import Path

def run_cmd(cmd: str, env: dict) -> str:
    p = subprocess.run(
        ["bash", "-lc", cmd],
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )
    if p.returncode != 0:
        raise RuntimeError(f"Command failed ({p.returncode}): {cmd}\n\nOutput:\n{p.stdout}")
    return p.stdout

def parse_times(output: str) -> dict:
    # Matches lines like: "Serial Time:  0.033970 sec"
    def grab(label: str):
        m = re.search(rf"{label}\s*Time:\s*([0-9]*\.?[0-9]+)\s*sec", output, re.IGNORECASE)
        return float(m.group(1)) if m else None

    m = re.search(r"Schedule:\s*([^\n\r]+)", output)
    sched = m.group(1).strip() if m else None

    return {
        "schedule_printed": sched,
        "serial_sec": grab("Serial"),
        "atomic_sec": grab("Atomic"),
        "manual_sec": grab("Manual"),
    }

def main():
    ap = argparse.ArgumentParser(description="OpenMP benchmark runner -> CSV")
    ap.add_argument("--exe", default="./bin/bench", help="Path to benchmark executable")
    ap.add_argument("--N", type=int, default=1_000_000, help="Samples (N)")
    ap.add_argument("--D", type=int, default=64, help="Dimension (D)")
    ap.add_argument("--threads", default="1,2,4,8", help="Comma list, e.g. 1,2,4,8,16")
    ap.add_argument("--schedules", default="static,dynamic,8;guided,8",
                    help='Schedules list. Use ";" between items. Examples: static ; dynamic,8 ; guided,16')
    ap.add_argument("--repeats", type=int, default=5, help="Repeats per config")
    ap.add_argument("--out", default="", help="Output CSV path (default: results/bench_<timestamp>.csv)")
    args = ap.parse_args()

    exe = args.exe
    if not Path(exe).exists():
        raise FileNotFoundError(f"Executable not found: {exe}")

    threads_list = [int(x.strip()) for x in args.threads.split(",") if x.strip()]
    schedules_list = [s.strip() for s in args.schedules.split(";") if s.strip()]

    out_csv = args.out.strip()
    if not out_csv:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        out_csv = f"results/bench_{ts}.csv"
    Path(out_csv).parent.mkdir(parents=True, exist_ok=True)

    header = [
        "timestamp",
        "N",
        "D",
        "omp_num_threads",
        "omp_schedule_requested",
        "schedule_printed",
        "serial_sec",
        "atomic_sec",
        "manual_sec",
        "run_idx"
    ]

    with open(out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=header)
        w.writeheader()

        for sched in schedules_list:
            for t in threads_list:
                for r in range(1, args.repeats + 1):
                    env = os.environ.copy()
                    env["OMP_NUM_THREADS"] = str(t)
                    env["OMP_SCHEDULE"] = sched

                    output = run_cmd(f"{exe} {args.N} {args.D}", env)
                    times = parse_times(output)

                    row = {
                        "timestamp": datetime.now().isoformat(timespec="seconds"),
                        "N": args.N,
                        "D": args.D,
                        "omp_num_threads": t,
                        "omp_schedule_requested": sched,
                        "schedule_printed": times["schedule_printed"],
                        "serial_sec": times["serial_sec"],
                        "atomic_sec": times["atomic_sec"],
                        "manual_sec": times["manual_sec"],
                        "run_idx": r,
                    }
                    w.writerow(row)

                    # quick console progress
                    print(f"[{sched:10}] threads={t:<3} run={r}/{args.repeats} manual={times['manual_sec']} sec")

    print(f"\n✅ Saved CSV: {out_csv}")

if __name__ == "__main__":
    main()
