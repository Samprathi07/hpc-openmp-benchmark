import os
import pandas as pd
import matplotlib.pyplot as plt

os.makedirs("plots", exist_ok=True)

df = pd.read_csv("results/timings.csv")

def finish_plot(title, xlabel, ylabel, outpath):
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(outpath, dpi=200)
    plt.close()
    print(f"Saved: {outpath}")

# Make plots separated by schedule
for schedule in sorted(df["schedule"].unique()):
    sdf = df[df["schedule"] == schedule].copy()
    outdir = f"plots/{schedule}"
    os.makedirs(outdir, exist_ok=True)

    # 1) Per-D thread scaling
    for D in sorted(sdf["D"].unique()):
        sub = sdf[sdf["D"] == D].sort_values("threads")

        t1_serial = sub.loc[sub["threads"] == 1, "serial_sec"].values[0]
        t1_atomic = sub.loc[sub["threads"] == 1, "atomic_sec"].values[0]
        t1_manual = sub.loc[sub["threads"] == 1, "manual_sec"].values[0]

        sub = sub.copy()
        sub["serial_speedup"] = t1_serial / sub["serial_sec"]
        sub["atomic_speedup"] = t1_atomic / sub["atomic_sec"]
        sub["manual_speedup"] = t1_manual / sub["manual_sec"]

        sub["serial_eff"] = sub["serial_speedup"] / sub["threads"]
        sub["atomic_eff"] = sub["atomic_speedup"] / sub["threads"]
        sub["manual_eff"] = sub["manual_speedup"] / sub["threads"]

        # Runtime
        plt.figure()
        plt.plot(sub["threads"], sub["serial_sec"], marker="o", label="Serial baseline")
        plt.plot(sub["threads"], sub["atomic_sec"], marker="o", label="Atomic")
        plt.plot(sub["threads"], sub["manual_sec"], marker="o", label="Manual reduction")
        finish_plot(
            title=f"Runtime vs Threads (D={D}, schedule={schedule})",
            xlabel="Threads",
            ylabel="Time (sec)",
            outpath=f"{outdir}/runtime_threads_D{D}.png"
        )

        # Speedup
        plt.figure()
        plt.plot(sub["threads"], sub["serial_speedup"], marker="o", label="Serial baseline")
        plt.plot(sub["threads"], sub["atomic_speedup"], marker="o", label="Atomic")
        plt.plot(sub["threads"], sub["manual_speedup"], marker="o", label="Manual reduction")
        finish_plot(
            title=f"Speedup vs Threads (D={D}, schedule={schedule})",
            xlabel="Threads",
            ylabel="Speedup (T1/Tp)",
            outpath=f"{outdir}/speedup_threads_D{D}.png"
        )

        # Efficiency
        plt.figure()
        plt.plot(sub["threads"], sub["serial_eff"], marker="o", label="Serial baseline")
        plt.plot(sub["threads"], sub["atomic_eff"], marker="o", label="Atomic")
        plt.plot(sub["threads"], sub["manual_eff"], marker="o", label="Manual reduction")
        finish_plot(
            title=f"Efficiency vs Threads (D={D}, schedule={schedule})",
            xlabel="Threads",
            ylabel="Efficiency",
            outpath=f"{outdir}/efficiency_threads_D{D}.png"
        )

    # 2) Dimension scaling for each method
    methods = [("serial_sec", "Serial baseline"),
               ("atomic_sec", "Atomic"),
               ("manual_sec", "Manual reduction")]

    for col, label in methods:
        plt.figure()
        for t in sorted(sdf["threads"].unique()):
            sub = sdf[sdf["threads"] == t].sort_values("D")
            plt.plot(sub["D"], sub[col], marker="o", label=f"threads={t}")

        finish_plot(
            title=f"{label}: Time vs Dimension (schedule={schedule})",
            xlabel="Dimension (D)",
            ylabel="Time (sec)",
            outpath=f"{outdir}/{label.lower().replace(' ', '_')}_time_vs_dimension.png"
        )

print("\n✅ All schedule-aware plots saved in plots/static and plots/dynamic.")