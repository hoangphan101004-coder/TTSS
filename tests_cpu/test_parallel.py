import hashlib
import unittest
from pathlib import Path

from cpu_long.parallel import iter_chunks, search_process_full
from src.data import load_candidates
from src.errors import InputError


class TestParallelFull(unittest.TestCase):
    def test_chunk_boundaries(self):
        candidates = [b"a", b"b", b"c", b"d", b"e"]

        actual = list(iter_chunks(candidates, 2))

        self.assertEqual(
            actual,
            [
                (0, [b"a", b"b"]),
                (2, [b"c", b"d"]),
                (4, [b"e"]),
            ],
        )

    def test_sample_targets(self):
        path = Path(__file__).parent / "data" / "small.jsonl"
        candidates = load_candidates(path)
        self.assertEqual(len(candidates), 7)

        cases = [
            ("dau", b"cat", 0),
            ("trung", b"abc", 1),
            ("cuoi", b"\x00", 6),
            ("khong_co", b"not-in-dictionary", None),
        ]

        for name, value, expected_index in cases:
            with self.subTest(case=name):
                target = hashlib.sha256(value).digest()
                actual = search_process_full(
                    candidates, target, workers=2, chunk_size=3
                )
                self.assertEqual(actual, (expected_index, 7))

    def test_small_inputs(self):
        target = hashlib.sha256(b"abc").digest()

        cases = [
            ([], (None, 0)),
            ([b"abc"], (0, 1)),
            ([b"cat"], (None, 1)),
            ([b"abc", b"abc"], (0, 2)),
        ]

        for candidates, expected in cases:
            with self.subTest(candidates=candidates):
                actual = search_process_full(
                    candidates, target, workers=4, chunk_size=1
                )
                self.assertEqual(actual, expected)

    def test_invalid_parameters(self):
        target = hashlib.sha256(b"abc").digest()

        cases = [
            (0, 1),
            (-1, 1),
            (True, 1),
            (62, 1),
            (2, 0),
            (2, -1),
            (2, True),
        ]

        for workers, chunk_size in cases:
            with self.subTest(workers=workers, chunk_size=chunk_size):
                with self.assertRaises(InputError):
                    search_process_full(
                        [b"abc"], target, workers, chunk_size
                    )


if __name__ == "__main__":
    unittest.main()