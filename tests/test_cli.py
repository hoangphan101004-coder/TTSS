from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src.cli import main
from src.errors import OpenCLError


class CliTests(unittest.TestCase):
    def test_devices_json_without_handles(self):
        output = io.StringIO()
        with patch('src.cli.list_gpu_devices', return_value=[]), redirect_stdout(output):
            self.assertEqual(main(['devices', '--format', 'json']), 0)
        self.assertEqual(json.loads(output.getvalue()), {'schema_version': 1, 'devices': []})

    def test_bad_args_json_and_no_gpu_side_effect(self):
        for argv in (['smoke'], ['smoke', '--platform-index', '0', '--device-index', '0', '--local-size', '0'], ['search']):
            with self.subTest(argv=argv), patch('src.cli.select_device') as select, redirect_stderr(io.StringIO()) as error:
                with self.assertRaises(SystemExit) as exit:
                    main(argv)
                self.assertEqual(exit.exception.code, 2)
                self.assertEqual(json.loads(error.getvalue())['error']['code'], 'ARGUMENT_INVALID')
                select.assert_not_called()

    def test_existing_output_is_preserved_without_gpu_call(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'old.json'
            path.write_text('preserve')
            with patch('src.cli.select_device') as select, redirect_stderr(io.StringIO()):
                self.assertEqual(main(['smoke', '--platform-index', '0', '--device-index', '0', '--output', str(path)]), 5)
            select.assert_not_called()
            self.assertEqual(path.read_text(), 'preserve')

    def test_runtime_error_code_and_structured_details(self):
        failure = OpenCLError('OPENCL_BUILD_ERROR', 'bad build', api='clBuildProgram', opencl_code=-11, build_log='details')
        with patch('src.cli.select_device', side_effect=failure), redirect_stderr(io.StringIO()) as error:
            self.assertEqual(main(['smoke', '--platform-index', '0', '--device-index', '0']), 4)
        self.assertEqual(json.loads(error.getvalue())['error']['build_log'], 'details')

    def test_success_file_only(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'new.json'
            with patch('src.cli.select_device'), patch('src.cli.run_smoke', return_value={'passed': True}), redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main(['smoke', '--platform-index', '0', '--device-index', '0', '--output', str(path)]), 0)
            self.assertEqual(json.loads(path.read_text()), {'passed': True})
            self.assertEqual(out.getvalue(), '')


if __name__ == '__main__':
    unittest.main()
