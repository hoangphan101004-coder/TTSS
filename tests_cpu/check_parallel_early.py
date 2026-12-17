import hashlib
from pathlib import Path

from cpu_long.parallel import search_process_early
from cpu_long.serial import search_serial_early
from src.data import load_candidates


def main():
    path = Path(__file__).parent / "data" / "small.jsonl"
    candidates = load_candidates(path)
    assert len(candidates) == 7

    target = hashlib.sha256(b"abc").digest()

    for batch_size, expected in [(2, (1, 2)), (3, (1, 3))]:
        serial = search_serial_early(candidates, target, batch_size)

        parallel = search_process_early(
            candidates,
            target,
            workers=2,
            chunk_size=1,
            batch_size=batch_size,
        )

        print(
            "batch_size:", batch_size,
            "| serial:", serial,
            "| parallel:", parallel,
        )

        assert serial == expected
        assert parallel == expected

    print("Kiem tra early ban dau dat")


if __name__ == "__main__":
    main()