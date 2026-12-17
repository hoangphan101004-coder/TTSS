import hashlib
import unittest
from pathlib import Path

from cpu_long.serial import search_serial_full
from src.data import load_candidates


class TestSerialFull(unittest.TestCase):
    def test_sample_cases(self):
        data_path = Path(__file__).parent / "data" / "small.jsonl"
        candidates = load_candidates(data_path)
        self.assertEqual(len(candidates), 7)

        cases = [
            ("dau", b"cat", 0),
            ("trung", b"abc", 1),
            ("giua", b"dog", 2),
            ("cuoi", b"\x00", 6),
            ("khong_co", b"not-in-dictionary", None),
        ]

        for name, value, expected_index in cases:
            with self.subTest(case=name):
                target = hashlib.sha256(value).digest()
                actual = search_serial_full(candidates, target)
                self.assertEqual(actual, (expected_index, 7))

    def test_empty_dictionary(self):
        target = hashlib.sha256(b"abc").digest()
        actual = search_serial_full([], target)
        self.assertEqual(actual, (None, 0))

    def test_empty_candidate(self):
        target = hashlib.sha256(b"").digest()
        actual = search_serial_full([b""], target)
        self.assertEqual(actual, (0, 1))

    def test_55_byte_candidate(self):
        candidate = b"a" * 55
        target = hashlib.sha256(candidate).digest()
        actual = search_serial_full([candidate], target)
        self.assertEqual(actual, (0, 1))


if __name__ == "__main__":
    unittest.main()