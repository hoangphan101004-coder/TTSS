import unittest
import numpy as np
from src.a1_dot import sequential, oracle

class Contracts(unittest.TestCase):
    def test_public_functions(self):
        a = np.ones(3, np.float32)
        for fn in (sequential, oracle):
            for b in (a[:1], a.astype(float), a * np.nan):
                with self.subTest(fn=fn.__name__, size=b.size, dtype=b.dtype):
                    with self.assertRaises(ValueError):
                        fn(a, b)


    def test_duplicate_sizes(self):
        import contextlib, io
        from src.a1_benchmark import parse
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            parse(['--output','unused','--sizes','2','3','4','4'])

    def test_git_optional(self):
        from unittest.mock import patch
        from src.a1_benchmark import head
        with patch('subprocess.check_output',side_effect=FileNotFoundError()):
            self.assertIsNone(head())
