import hashlib
import unittest

from cpu_long.serial import search_serial_early
from cpu_long.parallel import search_process_early
from src.errors import InputError


class TestEarly(unittest.TestCase):
    def assert_both(
        self, candidates, value, batch_size, expected,
        workers=2, chunk_size=3,
    ):
        target = hashlib.sha256(value).digest()

        serial = search_serial_early(
            candidates, target, batch_size
        )
        parallel = search_process_early(
            candidates, target, workers, chunk_size, batch_size
        )

        self.assertEqual(serial, expected)
        self.assertEqual(parallel, expected)

    def test_batch_boundaries(self):
        candidates = [b"a", b"b", b"c", b"a", b"d"]

        cases = [
            # target, batch_size, (first_index, processed_count)
            (b"a", 2, (0, 2)),
            (b"b", 2, (1, 2)),
            (b"c", 2, (2, 4)),
            (b"d", 2, (4, 5)),
            (b"missing", 2, (None, 5)),
            (b"c", 3, (2, 3)),
            (b"d", 10, (4, 5)),
        ]

        for value, batch_size, expected in cases:
            with self.subTest(value=value, batch_size=batch_size):
                self.assert_both(
                    candidates, value, batch_size, expected
                )

    def test_small_inputs(self):
        cases = [
            ([], b"a", (None, 0)),
            ([b"a"], b"a", (0, 1)),
            ([b"a"], b"missing", (None, 1)),
            ([b""], b"", (0, 1)),
        ]

        for candidates, value, expected in cases:
            with self.subTest(candidates=candidates, value=value):
                self.assert_both(
                    candidates, value, 2, expected,
                    workers=4, chunk_size=1,
                )

    def test_duplicate_across_chunks(self):
        candidates = [b"x", b"a", b"a", b"y"]

        for workers, chunk_size in [(1, 1), (2, 2), (4, 5)]:
            with self.subTest(workers=workers, chunk_size=chunk_size):
                self.assert_both(
                    candidates, b"a", 4, (1, 4),
                    workers=workers, chunk_size=chunk_size,
                )

    def test_invalid_batch_size(self):
        target = hashlib.sha256(b"a").digest()

        for batch_size in (0, -1, True, 1.5):
            with self.subTest(batch_size=batch_size):
                with self.assertRaises(InputError):
                    search_serial_early([], target, batch_size)

                with self.assertRaises(InputError):
                    search_process_early(
                        [], target,
                        workers=2,
                        chunk_size=1,
                        batch_size=batch_size,
                    )


if __name__ == "__main__":
    unittest.main()