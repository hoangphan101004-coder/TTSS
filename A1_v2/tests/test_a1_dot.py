import os
"""A1 edge, numerical, ownership and actual GPU integration tests."""
import math
import unittest
import numpy as np
from src.a1_dot import GPUDot, oracle, sequential, validate
from src.opencl_runtime import OpenCLRuntime, select_device


class TestA1CPU(unittest.TestCase):
    def test_known(self):
        for a, b, expected in [([], [], 0), ([1, 2, 3], [4, 5, 6], 32),
                                ([-1, 0, 2], [3, 8, -4], -11)]:
            x, y = np.array(a, np.float32), np.array(b, np.float32)
            validate(x, y)
            self.assertEqual(sequential(x, y), expected)
            self.assertEqual(oracle(x, y), expected)

    def test_invalid(self):
        a = np.ones(4, np.float32)
        for b in (a[:2], a.astype(np.float64), a.reshape(2, 2),
                  np.array([1, 2, math.inf, 4], np.float32),
                  np.array([1, 2, math.nan, 4], np.float32)):
            with self.assertRaises(ValueError): validate(a, b)
        with self.assertRaises(ValueError): validate(a[::2], a[::2])


class TestA1GPU(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Deliberately fail if the required GPU is absent; never silently skip evidence.
        cls.rt = OpenCLRuntime(select_device(int(os.getenv('A1_PLATFORM','0')), int(os.getenv('A1_DEVICE','0')))).__enter__()
        cls.addClassCleanup(cls.rt.close)
        cls.dot = GPUDot(cls.rt)

    def test_sizes_and_resources(self):
        rng = np.random.default_rng(20227051)
        mark = self.rt.live_resource_count
        for n in (0, 1, 31, 32, 33, 63, 64, 65, 127, 128, 129, 255, 256, 257, 10003):
            a = rng.integers(-16, 17, n).astype(np.float32)/16
            b = rng.integers(-16, 17, n).astype(np.float32)/16
            expected = oracle(a, b)
            for local in (32, 64, 128, 256):
                for groups in (1, 8, 32, 64):
                    with self.subTest(n=n, local=local, groups=groups):
                        result, _ = self.dot.run(a, b, local, groups)
                        self.assertEqual(result, expected)
                        self.assertEqual(self.rt.live_resource_count, mark)

    def test_real_and_cancellation(self):
        rng = np.random.default_rng(123)
        for a, b in [(rng.normal(size=10003).astype(np.float32),
                      rng.normal(size=10003).astype(np.float32)),
                     (np.array([1e8, 1, -1e8]*101, np.float32), np.ones(303, np.float32))]:
            expected = oracle(a, b)
            bound = max(1e-12, 4*a.size*np.finfo(np.float64).eps*
                        math.fsum(abs(float(x)*float(y)) for x, y in zip(a,b)))
            for local in (32, 64, 128, 256):
                actual, _ = self.dot.run(a, b, local, 8)
                self.assertLessEqual(abs(actual-expected), bound)
            self.assertLessEqual(abs(sequential(a,b)-expected), bound)

    def test_wide_range(self):
        a = np.array([2**54, 1, -(2**54)], np.float32)
        b = np.ones(3, np.float32)
        self.assertEqual(oracle(a,b),1)
        self.assertEqual(sequential(a,b),0)
        self.assertEqual(self.dot.run(a,b,32,1)[0],1)

    def test_grid_and_cleanup(self):
        from unittest.mock import patch
        for local in (32, 64, 128, 256):
            for groups in (1, 8, 32, 64):
                for delta in (-1, 0, 1):
                    a = np.ones(local * groups + delta, np.float32)
                    self.assertEqual(self.dot.run(a, a, local, groups)[0], len(a))
        for method, fail_at in (('buffer', 2), ('transfer', 2), ('transfer', 3), ('launch', 1)):
            mark = self.rt.live_resource_count
            original = getattr(self.rt, method)
            count = 0
            def fail(*args, **kw):
                nonlocal count
                count += 1
                if count == fail_at:
                    raise RuntimeError('injected')
                return original(*args, **kw)
            with patch.object(self.rt, method, side_effect=fail):
                with self.assertRaisesRegex(RuntimeError, 'injected'):
                    self.dot.run(a, a)
            self.assertEqual(mark, self.rt.live_resource_count)
            self.assertEqual(self.dot.run(a, a)[0], len(a))

    def test_configuration(self):
        a = np.ones(2, np.float32)
        for local, groups in ((3, 1), (512, 1), (128, 0), (128, -1)):
            with self.assertRaises(ValueError): self.dot.run(a, a, local, groups)


if __name__ == '__main__': unittest.main()
