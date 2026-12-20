import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt


folder = Path("results_cpu/full_v1")

with (folder / "summary.csv").open(
    encoding="utf-8", newline=""
) as stream:
    rows = list(csv.DictReader(stream))

sizes = sorted({
    int(row["candidate_count"]) for row in rows
})

configs = [
    ("serial", 1, "Sequential"),
    ("process", 1, "Process 1"),
    ("process", 2, "Process 2"),
    ("process", 4, "Process 4"),
]


def plot_metric(field, title, ylabel, filename, reference=None):
    fig, ax = plt.subplots(figsize=(10, 6))

    for engine, workers, label in configs:
        selected = sorted(
            [
                row for row in rows
                if row["engine"] == engine
                and int(row["workers"]) == workers
                and row[field] != ""
            ],
            key=lambda row: int(row["candidate_count"]),
        )

        if not selected:
            continue

        x = [int(row["candidate_count"]) for row in selected]
        y = [float(row[field]) for row in selected]

        ax.plot(x, y, marker="o", label=label)

    if reference is not None:
        ax.axhline(
            reference, color="gray", linestyle="--",
            label="Reference",
        )

    ax.set_xscale("log")
    ax.set_xticks(sizes)
    ax.set_xticklabels([f"{n:,}" for n in sizes])

    ax.set_title(title)
    ax.set_xlabel("Number of candidates")
    ax.set_ylabel(ylabel)
    ax.grid(True, alpha=0.3)
    ax.legend()

    fig.tight_layout()
    fig.savefig(folder / filename, dpi=300)
    plt.close(fig)


plot_metric(
    "median_ms",
    "Median execution time",
    "Time (ms)",
    "execution_time.png",
)

plot_metric(
    "speedup",
    "Speedup",
    "Speedup (S)",
    "speedup.png",
    reference=1,
)

plot_metric(
    "efficiency_pct",
    "Parallel efficiency",
    "Efficiency (%)",
    "efficiency.png",
    reference=100,
)

print("Da tao 3 bieu do tu summary.csv")
