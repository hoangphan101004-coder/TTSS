"""OpenCL GPU discovery, smoke, SHA-256 and batched search on synthetic data."""
import argparse
import json
from pathlib import Path
import sys
from time import perf_counter_ns

from .data import load_candidates, parse_target_hex
from .errors import InputError, OpenCLError
from .gpu_search import GPUSession
from .opencl_runtime import list_gpu_devices, select_device
from .output import file_sha256, git_state, metadata, write_result
from .reference import find_first_reference
from .smoke import run_smoke


class JsonParser(argparse.ArgumentParser):
    def error(self, message):
        print(json.dumps({'error': {'code': 'ARGUMENT_INVALID', 'message': message}}), file=sys.stderr)
        raise SystemExit(2)


def _write_result(result, output):
    text = json.dumps(result, ensure_ascii=False, indent=2) + '\n'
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


def main(argv=None):
    parser = JsonParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True, parser_class=JsonParser)
    devices = commands.add_parser('devices', help='Discover OpenCL GPU devices')
    devices.add_argument('--format', choices=['json'], default='json')
    smoke = commands.add_parser('smoke', help='Vector addition and boundary/build-log checks')
    smoke.add_argument('--platform-index', type=int, required=True)
    smoke.add_argument('--device-index', type=int, required=True)
    smoke.add_argument('--local-size', type=int, default=128)
    smoke.add_argument('--output', help='New JSON file; parent directory must exist')
    def local_size(value):
        if value == 'auto':
            return None
        try:
            number = int(value)
        except ValueError:
            raise argparse.ArgumentTypeError('local size must be a positive integer or auto')
        if number < 1:
            raise argparse.ArgumentTypeError('local size must be positive')
        return number
    for name in ('hash', 'search'):
        command = commands.add_parser(name)
        command.add_argument('--input', required=True)
        command.add_argument('--platform-index', type=int, required=True)
        command.add_argument('--device-index', type=int, required=True)
        command.add_argument('--batch-size', type=int, default=65536)
        command.add_argument('--local-size', type=local_size, default=None)
        command.add_argument('--output')
        command.add_argument('--verify', action='store_true', help='Check independent hashlib oracle outside measured search')
        if name == 'search':
            command.add_argument('--target-hex', required=True)
            command.add_argument('--mode', choices=['full', 'early'], default='full')
            command.add_argument('--format', choices=['json', 'csv'], default='json')
    args = parser.parse_args(argv)
    try:
        if args.command == 'devices':
            _write_result({'schema_version': 1, 'devices': [d.to_dict() for d in list_gpu_devices()]}, None)
        elif args.command == 'smoke':
            if args.local_size <= 0 or args.platform_index < 0 or args.device_index < 0:
                parser.error('Use nonnegative device indices and a positive local size')
            # Check destination early; exclusive creation still protects against races.
            if args.output and Path(args.output).exists():
                raise FileExistsError(f'Output already exists: {args.output}')
            device = select_device(args.platform_index, args.device_index)
            _write_result(run_smoke(device, args.local_size), args.output)
        else:
            if args.output and Path(args.output).exists():
                raise FileExistsError(f'Output already exists: {args.output}')
            provenance = git_state()
            start = perf_counter_ns()
            candidates = load_candidates(args.input)
            checksum = file_sha256(args.input)
            target = parse_target_hex(args.target_hex) if args.command == 'search' else None
            device = select_device(args.platform_index, args.device_index)
            with GPUSession(device) as session:
                if args.command == 'search':
                    result = session.search(candidates, target, mode=args.mode, batch_size=args.batch_size, local_size=args.local_size)
                else:
                    digests = session.hash_candidates(candidates, args.batch_size, args.local_size)
                    result = {'digests': [{'index': i, 'digest_hex': d.hex()} for i, d in enumerate(digests)],
                              'correctness_verified': False, 'timing': {}}
                setup_ms = session.setup_ms
            result['timing'].update(setup_ms=setup_ms, end_to_end_ms=(perf_counter_ns()-start)/1e6,
                                    end_to_end_includes_setup=True)
            if args.verify:
                if args.command == 'search':
                    valid = result['match_index'] == find_first_reference(candidates, target)
                else:
                    from .reference import sha256_reference
                    valid = digests == [sha256_reference(c) for c in candidates]
                if not valid:
                    raise OpenCLError('VERIFICATION_FAILED', 'GPU result differs from hashlib')
                result['correctness_verified'] = True
            result = {**metadata(device, candidates, checksum), **provenance, **result}
            write_result(result, args.output, getattr(args, 'format', 'json'))
    except InputError as exc:
        print(json.dumps({'error': {'code': exc.code, 'message': str(exc)}}), file=sys.stderr)
        return 2
    except OpenCLError as exc:
        print(json.dumps({'error': exc.to_dict()}, ensure_ascii=False), file=sys.stderr)
        return 3 if exc.code in ('OPENCL_UNAVAILABLE', 'DEVICE_NOT_FOUND', 'DEVICE_UNSUPPORTED', 'CONFIG_UNSUPPORTED') else 4
    except OSError as exc:
        print(json.dumps({'error': {'code': 'OUTPUT_IO_ERROR', 'message': str(exc)}}), file=sys.stderr)
        return 5
    except KeyboardInterrupt:
        print(json.dumps({'error': {'code': 'INTERRUPTED', 'message': 'Interrupted; cleanup attempted'}}), file=sys.stderr)
        return 130
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
