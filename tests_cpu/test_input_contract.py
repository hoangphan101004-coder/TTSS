import json
import tempfile
import unittest
from pathlib import Path

from src.data import load_candidates, parse_target_hex
from src.errors import InputError


class TestInputContract(unittest.TestCase):
    def test_valid_candidates(self):
        values = [
            "",
            "a",
            "x" * 54,
            "x" * 55,
            " a ",
            "\u0000",
            "a",
        ]

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "valid.jsonl"
            content = "".join(json.dumps(v) + "\n" for v in values)
            path.write_text(content, encoding="utf-8")

            actual = load_candidates(path)
            expected = [v.encode("ascii") for v in values]

            self.assertEqual(actual, expected)

            # File không có dòng nào là từ điển rỗng hợp lệ.
            path.write_bytes(b"")
            self.assertEqual(load_candidates(path), [])

    def test_invalid_files(self):
        cases = {
            "blank_line": b"\n",
            "number": b"123\n",
            "null": b"null\n",
            "array": b'["abc"]\n',
            "bad_json": b"abc\n",
            "unicode": (json.dumps("Việt") + "\n").encode("utf-8"),
            "too_long": (json.dumps("a" * 56) + "\n").encode("utf-8"),
            "bom": b'\xef\xbb\xbf"abc"\n',
            "bad_utf8": b"\xff\n",
        }

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.jsonl"

            for name, content in cases.items():
                with self.subTest(case=name):
                    path.write_bytes(content)

                    with self.assertRaises(InputError) as caught:
                        load_candidates(path)

                    self.assertEqual(
                        caught.exception.code, "INPUT_INVALID"
                    )

    def test_target_format(self):
        text = "ab" * 32
        expected = bytes.fromhex(text)

        self.assertEqual(parse_target_hex(text), expected)
        self.assertEqual(parse_target_hex(text.upper()), expected)

        invalid_values = [
            "",
            "a" * 63,
            "a" * 65,
            "g" * 64,
            " " + text,
            text + " ",
            "0x" + text,
            None,
            123,
        ]

        for value in invalid_values:
            with self.subTest(value=value):
                with self.assertRaises(InputError) as caught:
                    parse_target_hex(value)

                self.assertEqual(
                    caught.exception.code, "TARGET_INVALID"
                )


if __name__ == "__main__":
    unittest.main()