"""Reproducible synthetic JSONL datasets and per-candidate hashlib references."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import platform
import random
import string
import sys

from .models import validate_candidate
from .reference import sha256_reference

ALPHABET = string.ascii_letters + string.digits
GENERATOR_VERSION = 'synthetic-ascii-v1'
SMALL = (b'', b'a', b'abc', b' a ', b'a\x00b', b'x'*54, b'x'*55, b'abc', b'end')


def generated_candidates(count: int, seed: int):
    if type(count) is not int or count < 3 or type(seed) is not int or not 0 <= seed < 2**32:
        raise ValueError('count must be >= 3; seed must be a uint32 integer')
    rng = random.Random(seed)
    anchors = {0: f'first-{seed}'.encode(), count//2: f'middle-{seed}'.encode(),
               count-1: f'last-{seed}'.encode()}
    for i in range(count):
        # Consume the same RNG calls even where an anchor replaces a random candidate.
        length = rng.randint(1, 55)
        candidate = ''.join(rng.choice(ALPHABET) for _ in range(length)).encode('ascii')
        yield anchors.get(i, candidate)


def json_line(value) -> bytes:
    return (json.dumps(value, ensure_ascii=True, separators=(',', ':')) + '\n').encode('ascii')


def write_dataset(root: Path, name: str, candidates, selected: dict[str, bytes],
                  relative_dir: str, seed: int | None) -> dict:
    folder = root / relative_dir
    folder.mkdir(parents=True, exist_ok=True)
    input_path = folder / f'{name}.jsonl'
    reference_path = folder / f'{name}.reference.jsonl'
    target_digests = {label: sha256_reference(value) for label, value in selected.items()}
    first_matches = dict.fromkeys(selected)
    file_hash, reference_hash = hashlib.sha256(), hashlib.sha256()
    histogram = Counter()
    count = 0
    created = []
    try:
        with input_path.open('xb') as inputs:
            created.append(input_path)
            with reference_path.open('xb') as references:
                created.append(reference_path)
                for count, candidate in enumerate(candidates, 1):
                    validate_candidate(candidate)
                    digest = sha256_reference(candidate)
                    raw = json_line(candidate.decode('ascii'))
                    ref = json_line({'index': count-1, 'digest_hex': digest.hex()})
                    inputs.write(raw)
                    references.write(ref)
                    file_hash.update(raw)
                    reference_hash.update(ref)
                    histogram[len(candidate)] += 1
                    for label, target in target_digests.items():
                        if digest == target and first_matches[label] is None:
                            first_matches[label] = count-1
        if first_matches['absent'] is not None:
            raise ValueError('Absent target unexpectedly matches an input digest')
        if any(first_matches[label] is None for label in ('first', 'middle', 'last')):
            raise ValueError('A required target is missing')
    except BaseException:
        for path in reversed(created):
            path.unlink(missing_ok=True)
        raise
    return {
        'name': name, 'seed': seed, 'candidate_count': count,
        'input_file': input_path.relative_to(root).as_posix(), 'input_sha256': file_hash.hexdigest(),
        'reference_file': reference_path.relative_to(root).as_posix(),
        'reference_sha256': reference_hash.hexdigest(),
        'length_histogram': {str(k): v for k, v in sorted(histogram.items())},
        'targets': {label: {'candidate_hex': value.hex(), 'digest_hex': target_digests[label].hex(),
                           'expected_first_index': first_matches[label],
                           'found': first_matches[label] is not None}
                    for label, value in selected.items()},
        'absence_verification': 'Compared absent digest against every candidate digest',
    }


def generate_suite(output: str | Path, sizes=(1000, 10000, 100000, 1000000), seed=20261206):
    sizes = tuple(sizes)
    if (type(seed) is not int or not 0 <= seed < 2**32 or len(set(sizes)) != len(sizes)
            or any(type(n) is not int or n < 3 for n in sizes)):
        raise ValueError('Use a uint32 seed and distinct integer sizes >= 3')
    root = Path(output)
    # A fresh destination prevents mixing old and newly generated evidence.
    root.mkdir(parents=True, exist_ok=False)
    datasets = [write_dataset(root, 'small', SMALL,
                {'first': SMALL[0], 'middle': SMALL[len(SMALL)//2], 'last': SMALL[-1],
                 'absent': b'absent-small'}, '.', None)]
    for n in sizes:
        selected = {label: f'{label}-{seed}'.encode() for label in ('first', 'middle', 'last')}
        selected['absent'] = f'absent-{seed}'.encode()
        entry = write_dataset(root, f'n{n}', generated_candidates(n, seed), selected, 'generated', seed)
        expected = {'first': 0, 'middle': n//2, 'last': n-1}
        if any(entry['targets'][label]['expected_first_index'] != i for label, i in expected.items()):
            raise ValueError('Anchor digest has an earlier matching candidate')
        datasets.append(entry)
    manifest = {
        'schema_version': 1, 'generator_version': GENERATOR_VERSION, 'seed': seed,
        'environment': {'python': sys.version, 'os': platform.platform()},
        'encoding': 'ascii', 'file_encoding': 'UTF-8 without BOM; JSONL; LF',
        'max_candidate_bytes': 55, 'alphabet': ALPHABET,
        'rng': 'random.Random(seed); randint(1,55); choice(alphabet) once per byte',
        'length_rule': 'Uniform integer 1-55 before anchor replacement; see measured histogram',
        'target_rule': 'Replace indices 0, N//2, N-1 with first/middle/last-seed; hyphen outside alphabet',
        'duplicate_rule': 'Preserve duplicates; report smallest matching index',
        'small_rule': 'Fixed edge cases: empty, a, abc, spaces, NUL, 54/55 bytes, duplicate abc, end',
        'datasets': datasets,
    }
    (root / 'manifest.json').write_bytes(json_line(manifest))
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, help='New directory; existing paths are refused')
    parser.add_argument('--seed', type=int, default=20261206)
    parser.add_argument('--sizes', type=int, nargs='*', default=[1000, 10000, 100000, 1000000])
    args = parser.parse_args()
    try:
        manifest = generate_suite(args.output, args.sizes, args.seed)
    except (OSError, ValueError) as exc:
        print(f'Data generation failed: {exc}', file=sys.stderr)
        return 2
    print(json.dumps({'manifest': str(Path(args.output) / 'manifest.json'),
                      'counts': [d['candidate_count'] for d in manifest['datasets']]}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
