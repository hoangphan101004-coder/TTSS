import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TARGET = hashlib.sha256(b"abc").hexdigest()


class TestCPUCLI(unittest.TestCase):
    def run_cli(self, input_path, engine, mode):
        command = [
            sys.executable,
            "-m", "cpu_long.cli",
            "--input", str(input_path),
            "--target", TARGET,
            "--engine", engine,
            "--mode", mode,
            "--workers", "2" if engine == "process" else "1",
            "--chunk-size", "1",
            "--batch-size", "2",
        ]

        return subprocess.run(
            command,
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=60,
        )

    def test_valid_modes(self):
        input_path = ROOT / "tests_cpu" / "data" / "small.jsonl"

        for engine in ("serial", "process"):
            for mode in ("full", "early"):
                with self.subTest(engine=engine, mode=mode):
                    result = self.run_cli(input_path, engine, mode)

                    self.assertEqual(
                        result.returncode, 0, msg=result.stderr
                    )
                    self.assertEqual(result.stderr, "")

                    output = json.loads(result.stdout)

                    self.assertTrue(output["found"])
                    self.assertEqual(output["first_index"], 1)
                    self.assertEqual(output["candidate_count"], 7)
                    self.assertEqual(
                        output["processed_count"],
                        7 if mode == "full" else 2,
                    )
                    self.assertEqual(output["engine"], engine)
                    self.assertEqual(output["mode"], mode)
                    self.assertGreaterEqual(output["search_ms"], 0)
                    self.assertGreaterEqual(
                        output["end_to_end_ms"], output["search_ms"]
                    )

    def test_invalid_data_after_match(self):
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "invalid.jsonl"
            input_path.write_text(
                '"abc"\n123\n',
                encoding="utf-8",
            )

            for engine in ("serial", "process"):
                with self.subTest(engine=engine):
                    result = self.run_cli(
                        input_path, engine, "early"
                    )

                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")

                    error = json.loads(result.stderr)
                    self.assertEqual(
                        error["error"]["code"], "INPUT_INVALID"
                    )


if __name__ == "__main__":
    unittest.main()