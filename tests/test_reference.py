import hashlib
import random
import unittest

from src.errors import InputError
from src.reference import find_first_reference, sha256_reference


class ReferenceTests(unittest.TestCase):
    def test_published_known_answers(self):
        self.assertEqual(sha256_reference(b'').hex(),
                         'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855')
        self.assertEqual(sha256_reference(b'abc').hex(),
                         'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad')

    def test_all_lengths_with_controls(self):
        rng = random.Random(73)
        for length in range(56):
            candidate = bytes(rng.randrange(128) for _ in range(length))
            with self.subTest(length=length):
                self.assertEqual(sha256_reference(candidate), hashlib.sha256(candidate).digest())

    def test_first_middle_last_absent_empty_and_duplicate(self):
        values = [b'first', b'middle', b'last', b'middle']
        for candidate, expected in [(b'first', 0), (b'middle', 1), (b'last', 2), (b'absent', None)]:
            self.assertEqual(find_first_reference(values, hashlib.sha256(candidate).digest()), expected)
        self.assertIsNone(find_first_reference([], bytes(32)))
        self.assertEqual(find_first_reference([b'', b''], hashlib.sha256(b'').digest()), 0)

    def test_invalid_data_after_match_is_not_hidden(self):
        with self.assertRaises(InputError):
            find_first_reference([b'abc', b'x'*56], hashlib.sha256(b'abc').digest())

    def test_invalid_targets_and_candidates(self):
        for target in (b'', b'a'*31, b'a'*33, 'a'*32):
            with self.subTest(target=target), self.assertRaises(InputError):
                find_first_reference([], target)
        for value in (b'x'*56, b'\xff', 'abc'):
            with self.subTest(value=value), self.assertRaises(InputError):
                sha256_reference(value)


if __name__ == '__main__':
    unittest.main()
