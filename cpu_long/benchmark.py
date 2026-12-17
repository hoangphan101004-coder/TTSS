import argparse
import csv
import hashlib
import json
import os
import platform
import random
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter_ns

from src.data import load_candidates, parse_target_hex
from src.verify_data import verify_manifest

from .serial import search_serial_full
from .parallel import search_process_full


ROOT = Path(__file__).resolve().parents[1]


def git_output(*arguments):
    return subprocess.check_output(
        ["git", *arguments],
        cwd=ROOT,
        text=True,
        encoding="utf-8",
    ).strip()


def build_parser():
    parser = argparse.ArgumentParser(
        description="CPU full benchmark with correctness checks"
    )
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument(
        "--sizes", type=int, nargs="+",
        default=[1000, 100000, 1000000],
    )
    parser.add_argument(
        "--workers", type=int, nargs="+", default=[1, 2, 4]
    )
    parser.add_argument("--chunk-size", type=int, default=4096)
    parser.add_argument("--warmups", type=int, default=3)
    parser.add_argument("--repeats", type=int, default=7)
    parser.add_argument("--order-seed", type=int, default=20261206)
    return parser


def main():
    args = build_parser().parse_args()

    if (
        any(n < 3 for n in args.sizes)
        or len(set(args.sizes)) != len(args.sizes)
        or any(not 1 <= w <= 61 for w in args.workers)
        or len(set(args.workers)) != len(args.workers)
        or args.chunk_size <= 0
        or args.warmups < 0
        or args.repeats < 1
    ):
        raise ValueError("Invalid benchmark arguments")

    # Mã đo phải được Git theo dõi và đã commit.
    git_output("ls-files", "--error-unmatch", "cpu_long/benchmark.py")
    if git_output("status", "--porcelain"):
        raise ValueError("Commit pending changes before benchmarking")

    commit_sha = git_output("rev-parse", "HEAD")

    manifest_path = Path(args.manifest).resolve()
    audit = verify_manifest(manifest_path)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    datasets = {}
    for count in args.sizes:
        name = f"n{count}"
        entry = next(
            (d for d in manifest["datasets"] if d["name"] == name),
            None,
        )
        if entry is None or entry["candidate_count"] != count:
            raise ValueError(f"Missing or invalid dataset: {name}")

        target_info = entry["targets"]["absent"]
        if (
            target_info["found"] is not False
            or target_info["expected_first_index"] is not None
        ):
            raise ValueError(f"{name}: absent target is invalid")

        datasets[count] = entry

    environment_notes = (
        ROOT / "docs_cpu" / "environment.md"
    ).read_text(encoding="utf-8")

    # Không ghi đè số liệu của lần chạy trước.
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=False)

    configs = [("serial", 1)]
    configs.extend(("process", w) for w in args.workers)

    metadata = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "commit_sha": commit_sha,
        "python": sys.version,
        "os": platform.platform(),
        "processor": platform.processor(),
        "logical_cpu_count": os.cpu_count(),
        "environment_notes": environment_notes,
        "arguments": vars(args),
        "configs": configs,
        "manifest_source": str(manifest_path),
        "manifest_sha256": audit["manifest_sha256"],
        "manifest_snapshot": manifest,
        "timing_scope": (
            "Search call only; process includes pool creation, "
            "task transfer, execution, reduction and pool shutdown. "
            "Excludes file loading, validation and CSV output."
        ),
        "status": "running",
    }

    metadata_path = output / "metadata.json"

    def save_metadata():
        metadata_path.write_text(
            json.dumps(metadata, indent=2, ensure_ascii=True),
            encoding="utf-8",
        )

    save_metadata()

    fields = [
        "commit_sha", "dataset", "input_sha256", "data_seed",
        "candidate_count", "target_label", "target_hex",
        "mode", "engine", "workers", "chunk_size",
        "phase", "repeat", "order_in_round",
        "search_ms", "found", "first_index",
        "processed_count", "correct", "error",
    ]

    rng = random.Random(args.order_seed)
    measured_rows = 0

    try:
        with (output / "raw.csv").open(
            "x", newline="", encoding="utf-8"
        ) as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            stream.flush()

            for count in args.sizes:
                entry = datasets[count]
                input_path = manifest_path.parent / entry["input_file"]

                # Kiểm tra và đọc dữ liệu ngoài khoảng thời gian đo.
                actual_sha = hashlib.sha256(
                    input_path.read_bytes()
                ).hexdigest()
                if actual_sha != entry["input_sha256"]:
                    raise ValueError("Input changed after verification")

                candidates = load_candidates(input_path)
                if len(candidates) != count:
                    raise ValueError("Candidate count mismatch")

                target_hex = entry["targets"]["absent"]["digest_hex"]
                target = parse_target_hex(target_hex)

                for phase, rounds in (
                    ("warmup", args.warmups),
                    ("measure", args.repeats),
                ):
                    for repeat in range(1, rounds + 1):
                        order = configs.copy()
                        rng.shuffle(order)

                        for position, (engine, workers) in enumerate(order, 1):
                            row = {
                                "commit_sha": commit_sha,
                                "dataset": entry["name"],
                                "input_sha256": entry["input_sha256"],
                                "data_seed": entry["seed"],
                                "candidate_count": count,
                                "target_label": "absent",
                                "target_hex": target_hex,
                                "mode": "full",
                                "engine": engine,
                                "workers": workers,
                                "chunk_size": (
                                    args.chunk_size
                                    if engine == "process" else ""
                                ),
                                "phase": phase,
                                "repeat": repeat,
                                "order_in_round": position,
                            }

                            start = perf_counter_ns()
                            try:
                                if engine == "serial":
                                    result = search_serial_full(
                                        candidates, target
                                    )
                                else:
                                    result = search_process_full(
                                        candidates, target,
                                        workers, args.chunk_size,
                                    )
                            except Exception as exc:
                                elapsed = (perf_counter_ns() - start) / 1_000_000
                                row.update(
                                    search_ms=elapsed,
                                    correct=False,
                                    error=f"{type(exc).__name__}: {exc}",
                                )
                                writer.writerow(row)
                                stream.flush()
                                raise

                            elapsed = (perf_counter_ns() - start) / 1_000_000
                            first_index, processed_count = result
                            correct = result == (None, count)

                            row.update(
                                search_ms=elapsed,
                                found=first_index is not None,
                                first_index=first_index,
                                processed_count=processed_count,
                                correct=correct,
                                error="" if correct else "Wrong search result",
                            )
                            writer.writerow(row)
                            stream.flush()

                            if not correct:
                                raise ValueError("Wrong search result; stopped")

                            if phase == "measure":
                                measured_rows += 1

                            print(
                                entry["name"], phase, repeat,
                                engine, workers,
                                f"{elapsed:.3f} ms",
                                flush=True,
                            )

        metadata["status"] = "completed"
        metadata["measured_rows"] = measured_rows
        save_metadata()

    except BaseException as exc:
        metadata["status"] = "failed_or_interrupted"
        metadata["error"] = f"{type(exc).__name__}: {exc}"
        save_metadata()
        raise

    print(f"Completed: {measured_rows} measured rows")
    print(f"Results: {output.resolve()}")


if __name__ == "__main__":
    main()