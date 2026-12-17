import argparse
import json
from pathlib import Path

from src.data import load_candidates, parse_target_hex
from src.verify_data import verify_manifest
from cpu_long.serial import search_serial_full, search_serial_early
from cpu_long.parallel import search_process_full, search_process_early


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest")
    parser.add_argument("--dataset", default="n1000")
    args = parser.parse_args()

    manifest_path = Path(args.manifest)

    # Xác minh lại để phát hiện dữ liệu đã thay đổi.
    verify_manifest(manifest_path)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    entry = next(
        (item for item in manifest["datasets"]
         if item["name"] == args.dataset),
        None,
    )
    if entry is None:
        raise ValueError(f"Khong co dataset: {args.dataset}")

    input_path = manifest_path.parent / entry["input_file"]
    candidates = load_candidates(input_path)
    count = entry["candidate_count"]
    assert len(candidates) == count

    batch_size = 65536
    chunk_size = 4096
    workers = 2

    for label in ("first", "middle", "last", "absent"):
        target_info = entry["targets"][label]
        target = parse_target_hex(target_info["digest_hex"])
        expected_index = target_info["expected_first_index"]

        # Số ứng viên đến hết lô có kết quả, hoặc toàn bộ danh sách.
        expected_early_count = (
            count if expected_index is None
            else min(
                ((expected_index // batch_size) + 1) * batch_size,
                count,
            )
        )

        results = [
            ("serial/full",
             search_serial_full(candidates, target),
             (expected_index, count)),

            ("process/full",
             search_process_full(
                 candidates, target, workers, chunk_size
             ),
             (expected_index, count)),

            ("serial/early",
             search_serial_early(candidates, target, batch_size),
             (expected_index, expected_early_count)),

            ("process/early",
             search_process_early(
                 candidates, target, workers, chunk_size, batch_size
             ),
             (expected_index, expected_early_count)),
        ]

        for name, actual, expected in results:
            print(label, "|", name, "|", actual, "| expected:", expected)
            assert actual == expected, f"Sai ket qua: {label}, {name}"

    print("Tat ca 16 truong hop CPU khop manifest")


if __name__ == "__main__":
    main()
