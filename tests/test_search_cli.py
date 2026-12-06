from contextlib import redirect_stdout, redirect_stderr
import csv
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src.cli import main
import test_opencl_runtime as runtime_tests


class SearchCliTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        runtime_tests.NvidiaIntegrationTests.setUpClass()
        cls.device=runtime_tests.NvidiaIntegrationTests.device

    def test_real_search_json_and_csv(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'candidates.jsonl'
            path.write_text('"abc"\n"b"\n"abc"\n',encoding='utf-8')
            base=['search','--input',str(path),'--target-hex','ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad',
                  '--platform-index',str(self.device.platform_index),'--device-index',str(self.device.device_index),
                  '--batch-size','2','--mode','early','--verify']
            for format in ('json','csv'):
                with redirect_stdout(io.StringIO()) as output:
                    self.assertEqual(main(base+['--format',format]),0)
                if format=='json':
                    result=json.loads(output.getvalue())
                    self.assertEqual(result['match_index'],0)
                    self.assertTrue(result['correctness_verified'])
                    self.assertEqual(result['candidates_examined'],2)
                else:
                    result=list(csv.DictReader(io.StringIO(output.getvalue())))[0]
                    self.assertEqual(result['match_index'],'0')
                    self.assertEqual(result['correctness_verified'],'true')

    def test_bad_input_does_not_create_gpu_session(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'invalid.jsonl'
            path.write_text('"a"\n'+json.dumps('x'*56)+'\n',encoding='utf-8')
            with patch('src.cli.select_device') as select, redirect_stderr(io.StringIO()):
                code=main(['search','--input',str(path),'--target-hex','00'*32,'--platform-index','0','--device-index','0'])
            self.assertEqual(code,2)
            select.assert_not_called()


if __name__=='__main__':
    unittest.main()
