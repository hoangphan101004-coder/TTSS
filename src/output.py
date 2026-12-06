"""Machine-readable output and reproducibility metadata."""
from collections import Counter
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import platform
import subprocess
import sys
import uuid

import numpy as np


def git_state():
    root = Path(__file__).resolve().parents[1]
    def git(*args):
        return subprocess.run(['git', '-c', f'safe.directory={root.as_posix()}', *args],
                              cwd=root, capture_output=True, text=True)
    head, status = git('rev-parse', 'HEAD'), git('status', '--porcelain')
    return {'commit_sha': head.stdout.strip() if head.returncode == 0 else None,
            'working_tree_dirty': bool(status.stdout) if status.returncode == 0 else None}


def metadata(device, candidates, input_sha256=None, seed=None):
    return {'schema_version': 1, 'run_id': str(uuid.uuid4()),
            'recorded_at': datetime.now(timezone.utc).isoformat(),
            'input_sha256': input_sha256, 'seed': seed, 'encoding': 'ascii', 'max_candidate_bytes': 55,
            'length_distribution': {str(k): v for k, v in sorted(Counter(map(len, candidates)).items())},
            'environment': {'os': platform.platform(), 'python': sys.version, 'numpy': np.__version__,
                            **device.to_dict()}}


def file_sha256(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def csv_text(rows):
    flat = []
    for row in rows:
        record = {}
        for key, value in row.items():
            if key in ('timing', 'environment') and isinstance(value, dict):
                record.update({f'{key}_{k}': v for k, v in value.items()})
            else:
                record[key] = value
        flat.append(record)
    fields = list(dict.fromkeys(key for row in flat for key in row))
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=fields, lineterminator='\n')
    writer.writeheader()
    for row in flat:
        writer.writerow({k: ('true' if v else 'false') if isinstance(v, bool)
                         else json.dumps(v, separators=(',', ':')) if isinstance(v, (dict, list, tuple))
                         else v for k, v in row.items()})
    return stream.getvalue()


def write_result(result, output=None, format='json'):
    text = csv_text([result]) if format == 'csv' else json.dumps(result, ensure_ascii=False, indent=2)+'\n'
    if output is None:
        print(text, end='')
        return
    path = Path(output)
    created = False
    try:
        with path.open('x', encoding='utf-8', newline='\n') as stream:
            created = True
            stream.write(text)
    except BaseException as exc:
        if created:
            try:
                path.unlink(missing_ok=True)
            except OSError as cleanup:
                exc.add_note(f'Cannot remove partial output: {cleanup}')
        raise
