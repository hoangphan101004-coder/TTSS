import ctypes as ct
import hashlib
import random
import unittest

import numpy as np

from src.errors import InputError
from src.gpu_search import GPUSession
import test_opencl_runtime as runtime_tests


class Sha256Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        runtime_tests.NvidiaIntegrationTests.setUpClass()
        cls.device = runtime_tests.NvidiaIntegrationTests.device

    def test_every_length_controls_and_random_seeds(self):
        with GPUSession(self.device) as session:
            for seed in (0, 2026, 999):
                rng = random.Random(seed)
                values = [b'', b'a', b'abc', b' a ', b'\x00'*55]
                values += [bytes(rng.randrange(128) for _ in range(length)) for length in range(56) for _ in range(4)]
                self.assertEqual(session.hash_candidates(values, 31, 128), [hashlib.sha256(c).digest() for c in values])

    def test_counts_and_batches(self):
        with GPUSession(self.device) as session:
            for n in (0, 1, 2, 3, 127, 128, 129, 257):
                values = [str(i).encode() for i in range(n)]
                for local in (None, 1, 128):
                    with self.subTest(n=n, local=local):
                        self.assertEqual(session.hash_candidates(values, 128, local), [hashlib.sha256(c).digest() for c in values])

    def test_invalid_input_rejected_before_transfer(self):
        from unittest.mock import patch
        with GPUSession(self.device) as session:
            for values in ([b'x'*56], [b'\xff'], [b'valid', 'bad']):
                with patch.object(session.runtime, 'transfer') as transfer, self.assertRaises(InputError):
                    session.hash_candidates(values)
                transfer.assert_not_called()

    def test_digest_padding_canary(self):
        with GPUSession(self.device) as session:
            rt = session.runtime
            with rt.scope():
                values = [b'a']*129
                inputs, _ = session._inputs(values, 0)
                out = np.full((264, 32), 0xDB, dtype=np.uint8)
                output = rt.buffer(out.nbytes)
                rt.transfer(output, out)
                for i, arg in enumerate((*inputs, ct.c_uint32(129), output)):
                    rt.set_arg(session.digest_kernel, i, arg)
                rt.launch(session.digest_kernel, 129, 128)
                rt.transfer(output, out, read=True)
                self.assertTrue(all(row.tobytes() == hashlib.sha256(b'a').digest() for row in out[:129]))
                self.assertTrue(np.all(out[129:] == 0xDB))


if __name__ == '__main__':
    unittest.main()
