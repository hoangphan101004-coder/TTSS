"""Audit the published A2 record counts using only the Python standard library."""
import csv
import json
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def check(folder=BASE):
    session = json.loads((folder / "session.json").read_text(encoding="utf-8"))
    observations = read_rows(folder / "observations.csv")
    summary = read_rows(folder / "counts.csv")
    if len(summary) != 2 or {r["phase"] for r in summary} != {"warmup", "measured"}:
        raise ValueError("Unexpected summary phases")
    total = session["completed_runs"]
    if len(observations) != total or {int(r["record"]) for r in observations} != set(range(1, total + 1)):
        raise ValueError("Missing or duplicate record")
    counts = Counter((r["group"], r["phase"]) for r in observations)
    expected = Counter()
    for row in summary:
        phase = row["phase"]
        n = int(row["configurations"])
        repeats = int(row["runs_per_configuration"])
        if repeats != session[phase + "_per_config"] or n * repeats != int(row["runs"]):
            raise ValueError("Inconsistent summary for " + phase)
        for i in range(1, n + 1):
            expected[(f"G{i:02d}", phase)] = repeats
        verified = sum(r["verified"] == "true" for r in observations if r["phase"] == phase)
        if verified != int(row["verified"]) or verified != n * repeats:
            raise ValueError("Unverified record in " + phase)
    if counts != expected:
        raise ValueError("Incorrect number of records per group or phase")
    return total


if __name__ == "__main__":
    print(f"OK: {check()} records agree with counts.csv and session.json")
