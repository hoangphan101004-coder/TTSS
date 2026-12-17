import hashlib
from pathlib import Path

from cpu_long.parallel import search_process_full
from cpu_long.serial import search_serial_full
from src.data import load_candidates


def main():
    path = Path(__file__).parent / "data" / "small.jsonl"
    candidates = load_candidates(path)
    target = hashlib.sha256(b"abc").digest()

    expected = search_serial_full(candidates, target)
    assert expected == (1, 7)

    for workers in (1, 2, 4):
        actual = search_process_full(
            candidates,
            target,
            workers=workers,
            chunk_size=3,
        )
        print("workers:", workers, "| actual:", actual)
        assert actual == expected

    print("Kiem tra song song ban dau dat")


if __name__ == "__main__":
    main()