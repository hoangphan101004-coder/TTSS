"""Audit files, checksums, every reference digest, and manifest target answers."""
import argparse
from collections import Counter
import hashlib
from itertools import zip_longest
import json
from pathlib import Path
import sys

from .data import load_candidates, parse_target_hex
from .models import validate_candidate


def file_sha256(path: Path) -> str:
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def verify_manifest(path: str | Path) -> dict:
    path = Path(path)
    root = path.parent.resolve()
    manifest = json.loads(path.read_text(encoding='utf-8'))
    if manifest['schema_version'] != 1 or manifest['encoding'] != 'ascii':
        raise ValueError('Unsupported manifest format')
    results = []
    for entry in manifest['datasets']:
        files = {}
        for kind in ('input', 'reference'):
            file = (root / entry[f'{kind}_file']).resolve()
            if not file.is_relative_to(root):
                raise ValueError('Manifest file path escapes dataset directory')
            if file_sha256(file) != entry[f'{kind}_sha256']:
                raise ValueError(f'{entry["name"]}: {kind} checksum mismatch')
            files[kind] = file
        candidates = load_candidates(files['input'])
        histogram = Counter(map(len, candidates))
        if len(candidates) != entry['candidate_count'] or {str(k): v for k, v in histogram.items()} != entry['length_histogram']:
            raise ValueError('Candidate count or length histogram mismatch')
        targets = {}
        for label in ('first', 'middle', 'last', 'absent'):
            target = entry['targets'][label]
            value = bytes.fromhex(target['candidate_hex'])
            validate_candidate(value)
            digest = parse_target_hex(target['digest_hex'])
            if hashlib.sha256(value).digest() != digest:
                raise ValueError('Target candidate/digest mismatch')
            targets[label] = digest
        matches = dict.fromkeys(targets)
        with files['reference'].open(encoding='utf-8') as stream:
            for i, (candidate, line) in enumerate(zip_longest(candidates, stream)):
                if candidate is None or line is None:
                    raise ValueError('Reference row count mismatch')
                row = json.loads(line)
                digest = hashlib.sha256(candidate).digest()
                if type(row['index']) is not int or row['index'] != i or row['digest_hex'] != digest.hex():
                    raise ValueError(f'Reference mismatch at index {i}')
                for label, target in targets.items():
                    if digest == target and matches[label] is None:
                        matches[label] = i
        for label, first_index in matches.items():
            expected = entry['targets'][label]
            if (expected['expected_first_index'] != first_index
                    or expected['found'] is not (first_index is not None)):
                raise ValueError(f'{label}: expected answer mismatch')
        positions = {'first': 0, 'middle': len(candidates)//2, 'last': len(candidates)-1, 'absent': None}
        if matches != positions:
            raise ValueError('Target positions or absence do not satisfy suite contract')
        results.append({'name': entry['name'], 'candidate_count': len(candidates),
                        'checksums_verified': True, 'all_digests_verified': True,
                        'target_indices': matches})
    return {'scope': 'Host/hashlib data audit only; no GPU execution or benchmark',
            'manifest_sha256': file_sha256(path), 'datasets': results}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest')
    args = parser.parse_args()
    try:
        result = verify_manifest(args.manifest)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f'Data verification failed: {exc}', file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
