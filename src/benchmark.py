"""Reproducible GPU-only benchmark matrix; oracle work is outside measured search."""
import argparse
import csv
import ctypes as ct
import io
import json
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns

from .data import load_candidates
from .gpu_search import GPUSession
from .opencl_runtime import select_device
from .output import csv_text, file_sha256, git_state, metadata
from .reference import find_first_reference, sha256_reference


def power_status():
    class Power(ct.Structure):
        _fields_ = [(n, ct.c_ubyte) for n in ('ac', 'flag', 'percent', 'reserved')] + [(n, ct.c_uint32) for n in ('life', 'full')]
    try:
        fn = ct.WinDLL('kernel32').GetSystemPowerStatus
        fn.argtypes, fn.restype = [ct.POINTER(Power)], ct.c_int32
        status = Power()
        if fn(ct.byref(status)):
            return {'ac_power': {0: False, 1: True}.get(status.ac), 'battery_percent': status.percent if status.percent <= 100 else None}
    except (OSError, AttributeError):
        pass
    return {'ac_power': None, 'battery_percent': None}


def command_output(args):
    try:
        result = subprocess.run(args, capture_output=True, text=True, timeout=15)
        return result.stdout.strip() if result.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def telemetry(gpu_uuid):
    raw = command_output(['nvidia-smi', '-i', gpu_uuid, '--query-gpu=temperature.gpu,power.draw,utilization.gpu', '--format=csv,noheader,nounits']) if gpu_uuid else None
    values = next(csv.reader(io.StringIO(raw)), []) if raw else []
    def number(index):
        try:
            return float(values[index].strip())
        except (ValueError, IndexError):
            return None
    return {**power_status(), 'temperature_c': number(0), 'power_w': number(1), 'utilization_percent': number(2)}


def run_benchmark(manifest_path, output, platform_index, device_index):
    root = Path(output)
    root.mkdir(parents=True, exist_ok=False)
    manifest_path = Path(manifest_path)
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    provenance = git_state()
    device = select_device(platform_index, device_index)
    gpu_uuid = None
    identities = command_output(['nvidia-smi', '--query-gpu=uuid,name', '--format=csv,noheader'])
    for record in csv.reader(io.StringIO(identities or '')):
        if len(record) == 2 and record[1].strip() == device.name:
            gpu_uuid = record[0].strip()
    datasets = {}
    for entry in manifest['datasets']:
        if entry['candidate_count'] not in (1000, 10000, 100000, 1000000):
            continue
        path = manifest_path.parent / entry['input_file']
        if file_sha256(path) != entry['input_sha256']:
            raise ValueError(f'Input checksum mismatch: {path}')
        values = load_candidates(path)
        if len(values) != entry['candidate_count']:
            raise ValueError('Input count mismatch')
        datasets[entry['name']] = {'path': path, 'values': values, 'sha256': entry['input_sha256'], 'seed': entry['seed']}
    if set(datasets) != {'n1000', 'n10000', 'n100000', 'n1000000'}:
        raise ValueError('Benchmark requires the four standard generated sizes')
    inputs = root/'inputs'
    inputs.mkdir()
    for length in (8, 32, 55):
        values = [f'{i:08d}'.encode() + b'x'*(length-8) for i in range(100000)]
        path = inputs/f'fixed-{length}.jsonl'
        path.write_text(''.join(json.dumps(v.decode())+'\n' for v in values), encoding='utf-8', newline='\n')
        datasets[f'fixed{length}'] = {'path': path, 'values': values, 'sha256': file_sha256(path), 'seed': None}
    configs = []
    def add(family, dataset, *, local=128, batch=65536, mode='full', position='last'):
        values = datasets[dataset]['values']
        candidate = {'first': values[0], 'middle': values[len(values)//2], 'last': values[-1], 'absent': b'absent-benchmark-only'}[position]
        target = sha256_reference(candidate)
        expected = find_first_reference(values, target)
        configs.append({'config_id': f'{family}-{dataset}-L{local}-B{batch}-{mode}-{position}',
                        'family': family, 'dataset': dataset, 'local_size': local, 'batch_size': batch,
                        'mode': mode, 'target_position': position, 'target_hex': target.hex(), 'expected_index': expected})
    for n in (1000, 10000, 100000, 1000000):
        add('scale', f'n{n}')
    for local in (32, 64, 128):
        add('local', 'n100000', local=local)
    for batch in (4096, 16384, 65536):
        add('batch', 'n100000', batch=batch)
    for length in (8, 32, 55):
        add('length', f'fixed{length}')
    for mode in ('full', 'early'):
        for position in ('first', 'middle', 'last', 'absent'):
            add('position', 'n100000', batch=16384, mode=mode, position=position)
    shared_metadata = {key: metadata(device, d['values'], d['sha256'], d['seed']) for key, d in datasets.items()}
    plan = {'schema_version': 1, **provenance, 'device': device.to_dict(), 'gpu_uuid': gpu_uuid,
            'kernel_sha256': file_sha256(Path(__file__).resolve().parents[1]/'kernels/sha256.cl'),
            'warmup_per_config': 3, 'measured_per_config': 7, 'shuffle_seed': 7606,
            'end_to_end_includes_setup': False, 'file_cache': 'OS cache retained',
            'configs': configs, 'initial_telemetry': telemetry(gpu_uuid),
            'active_power_scheme': command_output(['powercfg', '/getactivescheme']),
            'background_processes': command_output(['tasklist', '/FO', 'CSV', '/NH']),
            'datasets': {k: {'path': str(d['path']), 'sha256': d['sha256'], 'seed': d['seed']} for k, d in datasets.items()}}
    (root/'plan.json').write_text(json.dumps(plan, indent=2), encoding='utf-8')
    rows, rng = [], random.Random(7606)
    with GPUSession(device) as session, (root/'runs.jsonl').open('x', encoding='utf-8') as stream:
        # Preflight every configuration before any measured work.
        for config in configs:
            session.runtime.launch_shape(session.match_kernel, 1, config['local_size'])
        for phase, repeats in (('warmup', 3), ('measured', 7)):
            for repeat in range(repeats):
                order = configs.copy()
                rng.shuffle(order)
                for config in order:
                    dataset = datasets[config['dataset']]
                    before = telemetry(gpu_uuid)
                    start = perf_counter_ns()
                    if file_sha256(dataset['path']) != dataset['sha256']:
                        raise ValueError('Input changed during benchmark')
                    values = load_candidates(dataset['path'])
                    result = session.search(values, bytes.fromhex(config['target_hex']), mode=config['mode'],
                                            batch_size=config['batch_size'], local_size=config['local_size'])
                    e2e = (perf_counter_ns()-start)/1e6
                    after = telemetry(gpu_uuid)
                    expected = config['expected_index']
                    count = len(values) if config['mode'] == 'full' or expected is None else min(len(values), (expected//config['batch_size']+1)*config['batch_size'])
                    if result['match_index'] != expected or result['found'] != (expected is not None) or result['candidates_examined'] != count:
                        raise AssertionError(f'Oracle mismatch: {config["config_id"]}')
                    result['correctness_verified'] = True
                    result['timing'].update(setup_ms=session.setup_ms, end_to_end_ms=e2e, end_to_end_includes_setup=False)
                    # Unique metadata for each run without histogram recomputation inside timing.
                    import uuid
                    from datetime import datetime, timezone
                    row = {**shared_metadata[config['dataset']], **provenance, **result,
                           'run_id': str(uuid.uuid4()), 'recorded_at': datetime.now(timezone.utc).isoformat(),
                           'config_id': config['config_id'], 'family': config['family'], 'dataset': config['dataset'],
                           'target_position': config['target_position'], 'phase': phase, 'repeat': repeat,
                           'expected_index': expected, 'telemetry_before': before, 'telemetry_after': after}
                    stream.write(json.dumps(row)+'\n')
                    stream.flush()
                    rows.append(row)
                    if len(rows) % 5 == 0:
                        print(f'{len(rows)}/{len(configs)*10}: {config["config_id"]}', file=sys.stderr, flush=True)
        plan['setup_ms'] = session.setup_ms
    (root/'runs.csv').write_text(csv_text(rows), encoding='utf-8', newline='\n')
    plan['completed_runs'] = len(rows)
    plan['final_telemetry'] = telemetry(gpu_uuid)
    plan['runtime_closed'] = session.runtime.closed
    plan['tracked_resources_after_close'] = session.runtime.live_resource_count
    (root/'completed.json').write_text(json.dumps(plan, indent=2), encoding='utf-8')
    return {'output': str(root), 'runs': len(rows), 'all_verified': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', default='data/manifest.json')
    parser.add_argument('--output', required=True)
    parser.add_argument('--platform-index', required=True, type=int)
    parser.add_argument('--device-index', required=True, type=int)
    args = parser.parse_args()
    print(json.dumps(run_benchmark(args.manifest, args.output, args.platform_index, args.device_index)))


if __name__ == '__main__':
    main()
