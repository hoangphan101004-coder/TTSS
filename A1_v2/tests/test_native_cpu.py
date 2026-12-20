"""Run against the actual compiled library in the OpenMP workflow."""
from pathlib import Path
import math
import unittest

import numpy as np

from src.native_cpu import CPU
from src.a1_dot import oracle


@unittest.skipUnless(Path('dot.dll').is_file(), 'OpenMP DLL has not been built')
class NativeTests(unittest.TestCase):
    def verify(self, a, b):
        reference = oracle(a, b)
        scale = math.fsum(abs(float(x)*float(y)) for x,y in zip(a,b))
        bound = max(1e-12, 4*len(a)*np.finfo(float).eps*scale)
        cpu = CPU(a, b, [1,2])
        try:
            for name,p in [('serial',1),('threads',1),('threads',2)]:
                value,actual,_ = cpu.run(name,p)
                self.assertEqual(actual,p)
                self.assertLessEqual(abs(reference-value),bound)
            with self.assertRaises(ValueError):
                cpu.run('serial',2)
        finally:
            cpu.close()
        with self.assertRaises(RuntimeError):
            cpu.run('threads',1)

    def test_signed_and_empty(self):
        for a,b in [([],[]),([1,2,3],[4,5,6]),([-1,0,2],[3,8,-4]),([0],[9])]:
            self.verify(np.array(a,np.float32),np.array(b,np.float32))

    def test_fractions(self):
        rng = np.random.default_rng(20227051)
        self.verify(rng.normal(size=4097).astype(np.float32),
                    rng.normal(size=4097).astype(np.float32))
        self.verify(np.array([2**54,1,-2**54],np.float32),np.ones(3,np.float32))
