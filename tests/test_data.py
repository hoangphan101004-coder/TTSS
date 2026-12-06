import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from src.data import check_buffer_sizes, load_candidates, pack_batch, parse_target_hex
from src.errors import InputError
from src.models import UINT32_MAX


class DataTests(unittest.TestCase):
    def load(self, raw):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'input.jsonl'
            path.write_bytes(raw)
            return load_candidates(path)

    def test_empty_file(self):
        self.assertEqual(self.load(b''), [])

    def test_controls_spaces_duplicates_crlf_and_no_final_newline(self):
        values = ['', ' a ', 'a\x00b', 'a\nb', '\r', 'abc', 'abc', 'x'*55]
        raw = '\r\n'.join(json.dumps(v) for v in values).encode()
        self.assertEqual(self.load(raw), [v.encode() for v in values])

    def test_invalid_jsonl_with_line_number(self):
        invalid = [b'\n', b'null\n', b'123\n', b'[]\n', b'{}\n', b'true\n',
                   b'"a" "b"\n', b'"bad\x00"\n', b'"\\ud800"\n', b'"\\u00e9"\n',
                   json.dumps('x'*56).encode()]
        for raw in invalid:
            with self.subTest(raw=raw), self.assertRaisesRegex(InputError, 'Line 2'):
                self.load(b'"valid"\n' + raw)

    def test_bom_and_invalid_utf8(self):
        for raw in (b'\xef\xbb\xbf"abc"\n', b'"\xff"\n'):
            with self.subTest(raw=raw), self.assertRaises(InputError):
                self.load(raw)

    def test_missing_input_error_code(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(InputError) as error:
                load_candidates(Path(directory)/'missing')
            self.assertEqual(error.exception.code, 'INPUT_IO_ERROR')

    def test_hex_strictness(self):
        self.assertEqual(parse_target_hex('AB'*32), b'\xab'*32)
        for text in ('a'*63, 'a'*65, 'g'*64, '0x'+'ab'*32, ' '+'ab'*32,
                     'ab '*32, 'ab'*32+'\n', None, b'00'*32):
            with self.subTest(text=text), self.assertRaises(InputError):
                parse_target_hex(text)

    def test_pack_roundtrip_endian_and_large_host_base(self):
        candidates = [b'ab', b'', b'c', b' a ', b'\x00', b'x'*55]
        for order, expected in [('little', b'\x02\x00\x00\x00'), ('big', b'\x00\x00\x00\x02')]:
            with self.subTest(order=order):
                batch = pack_batch(candidates, 2**40, order)
                self.assertEqual(batch.count, len(candidates))
                self.assertEqual(batch.base_index, 2**40)
                self.assertEqual(batch.offsets[:3].tolist(), [0, 2, 2])
                self.assertEqual(batch.offsets.tobytes()[4:8], expected)
                self.assertEqual(batch.payload_bytes, sum(map(len, candidates)))
                for array in (batch.payload, batch.offsets, batch.lengths):
                    self.assertTrue(array.flags.c_contiguous)
                for i, candidate in enumerate(candidates):
                    start, length = int(batch.offsets[i]), int(batch.lengths[i])
                    self.assertEqual(batch.payload[start:start+length].tobytes(), candidate)
                self.assertEqual(batch.payload.dtype, np.dtype('uint8'))

    def test_empty_pack_and_dummy_payload(self):
        self.assertEqual(pack_batch([]).payload.size, 0)
        batch = pack_batch([b'', b''])
        self.assertEqual(batch.payload.size, 1)
        self.assertEqual(batch.payload_bytes, 0)
        self.assertEqual(batch.offsets.tolist(), [0, 0])
        self.assertEqual(batch.lengths.tolist(), [0, 0])

    def test_pack_rejects_bad_inputs(self):
        for candidates in ([b'x'*56], [b'\xff'], ['abc'], [bytearray(b'abc')]):
            with self.subTest(candidates=candidates), self.assertRaises(InputError):
                pack_batch(candidates)
        for options in ({'base_index': -1}, {'base_index': True}, {'byteorder': 'native'}, {'address_bits': 16}):
            with self.subTest(options=options), self.assertRaises(InputError):
                pack_batch([b'a'], **options)

    def test_overflow_checked_without_large_allocation(self):
        check_buffer_sizes(UINT32_MAX, UINT32_MAX, 64)
        check_buffer_sizes(0, UINT32_MAX, 32)
        for count, size, bits in [(UINT32_MAX+1, 0, 64), (0, UINT32_MAX+1, 64),
                                   (-1, 0, 64), (1, -1, 64), (True, 0, 64),
                                   (2**27, 0, 32)]:
            with self.subTest(count=count, size=size, bits=bits), self.assertRaises(InputError):
                check_buffer_sizes(count, size, bits)

    def test_count_overflow_before_iteration(self):
        class HugeSequence:
            def __len__(self):
                return UINT32_MAX+1

            def __iter__(self):
                raise AssertionError('Must reject count before iteration')
        with self.assertRaises(InputError):
            pack_batch(HugeSequence())


if __name__ == '__main__':
    unittest.main()
