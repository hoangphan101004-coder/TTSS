import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from src.generate_data import generate_suite, generated_candidates
from src.verify_data import verify_manifest


class GenerationTests(unittest.TestCase):
    def test_reproducible_suite_and_all_references(self):
        with tempfile.TemporaryDirectory() as directory:
            first, second = [Path(directory)/name for name in ('a', 'b')]
            a = generate_suite(first, (3, 17, 129), seed=123)
            b = generate_suite(second, (3, 17, 129), seed=123)
            self.assertEqual(a, b)
            self.assertEqual((first/'manifest.json').read_bytes(), (second/'manifest.json').read_bytes())
            report = verify_manifest(first/'manifest.json')
            self.assertEqual([d['candidate_count'] for d in report['datasets']], [9, 3, 17, 129])
            for entry in a['datasets']:
                for kind in ('input', 'reference'):
                    p = entry[f'{kind}_file']
                    self.assertEqual((first/p).read_bytes(), (second/p).read_bytes())
                self.assertEqual(sum(entry['length_histogram'].values()), entry['candidate_count'])

    def test_seed_changes_generated_data(self):
        self.assertNotEqual(list(generated_candidates(20, 1)), list(generated_candidates(20, 2)))

    def test_bad_generator_options_and_existing_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)/'suite'
            for sizes, seed in [([2], 1), ([3, 3], 1), ([3], -1), ([3], 2**32), ([True], 1)]:
                with self.subTest(sizes=sizes, seed=seed), self.assertRaises(ValueError):
                    generate_suite(root, sizes, seed)
                self.assertFalse(root.exists())
            generate_suite(root, ())
            original = (root/'small.jsonl').read_bytes()
            with self.assertRaises(FileExistsError):
                generate_suite(root, ())
            self.assertEqual((root/'small.jsonl').read_bytes(), original)

    def test_checksum_tampering_detected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)/'suite'
            generate_suite(root, ())
            with (root/'small.jsonl').open('ab') as stream:
                stream.write(b'"extra"\n')
            with self.assertRaisesRegex(ValueError, 'checksum'):
                verify_manifest(root/'manifest.json')

    def test_reference_wrong_even_after_checksum_updated(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)/'suite'
            manifest = generate_suite(root, ())
            ref = root/'small.reference.jsonl'
            rows = ref.read_text().splitlines()
            row = json.loads(rows[0])
            row['digest_hex'] = '00'*32
            rows[0] = json.dumps(row)
            ref.write_text('\n'.join(rows)+'\n', encoding='utf-8')
            manifest['datasets'][0]['reference_sha256'] = hashlib.sha256(ref.read_bytes()).hexdigest()
            (root/'manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'Reference mismatch'):
                verify_manifest(root/'manifest.json')

    def test_manifest_wrong_answer_and_path_escape(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)/'suite'
            manifest = generate_suite(root, ())
            entry = manifest['datasets'][0]
            entry['targets']['middle']['expected_first_index'] = 0
            (root/'manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'expected answer'):
                verify_manifest(root/'manifest.json')
            entry['input_file'] = '../outside'
            (root/'manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'escapes'):
                verify_manifest(root/'manifest.json')


if __name__ == '__main__':
    unittest.main()
