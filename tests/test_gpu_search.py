import hashlib
import random
import unittest
from unittest.mock import patch

from src.errors import InputError, OpenCLError
from src.gpu_search import GPUSession
from src.reference import find_first_reference
import test_opencl_runtime as runtime_tests


class SearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        runtime_tests.NvidiaIntegrationTests.setUpClass()
        cls.device = runtime_tests.NvidiaIntegrationTests.device

    def test_positions_duplicates_modes_and_batch_seams(self):
        with GPUSession(self.device) as session:
            baseline = session.runtime.live_resource_count
            for seed in (0, 27, 991):
                rng = random.Random(seed)
                values = [bytes(rng.randrange(128) for _ in range(rng.randrange(56))) for _ in range(259)]
                values[128] = values[0]
                for candidate in (values[0], values[127], values[129], values[-1], b'absent-target'):
                    target = hashlib.sha256(candidate).digest()
                    expected = find_first_reference(values, target)
                    for batch in (1, 127, 128, 512):
                        for mode in ('full', 'early'):
                            with self.subTest(seed=seed, batch=batch, mode=mode, expected=expected):
                                result = session.search(values, target, mode=mode, batch_size=batch, local_size=128)
                                self.assertEqual(result['match_index'], expected)
                                self.assertEqual(result['found'], expected is not None)
                                count = len(values) if mode == 'full' or expected is None else min(len(values), (expected//batch+1)*batch)
                                self.assertEqual(result['candidates_examined'], count)
                                self.assertEqual(session.runtime.live_resource_count, baseline)

    def test_empty_small_and_all_empty_candidates(self):
        with GPUSession(self.device) as session:
            for values in ([], [b''], [b'', b'', b''], [b'a'], [b'a', b'b'], [b'a', b'b', b'c']):
                for target_value in (b'', b'a', b'c', b'absent'):
                    target = hashlib.sha256(target_value).digest()
                    expected = find_first_reference(values, target)
                    for mode in ('full', 'early'):
                        self.assertEqual(session.search(values, target, mode=mode, batch_size=2)['match_index'], expected)

    def test_invalid_trailing_candidate_and_config(self):
        with GPUSession(self.device) as session:
            target = hashlib.sha256(b'a').digest()
            for values, kwargs in [([b'a', b'x'*56], {}), ([b'a'], {'batch_size': 0}),
                                   ([b'a'], {'batch_size': True}), ([b'a'], {'mode': 'bad'}),
                                   ([b'a'], {'local_size': -1})]:
                with patch.object(session.runtime, 'transfer') as transfer, self.assertRaises(InputError):
                    session.search(values, target, **kwargs)
                transfer.assert_not_called()
            for target in (b'', b'x'*31, b'x'*33, None, 'a'*32):
                with self.assertRaises(InputError):
                    session.search([b'a'], target)
            with self.assertRaises(OpenCLError):
                session.search([b'a'], bytes(32), local_size=100000)


if __name__ == '__main__':
    unittest.main()
