import argparse
import json
import sys
from time import perf_counter_ns

from src.data import load_candidates, parse_target_hex
from src.errors import InputError, ProjectError

from .serial import search_serial_full, search_serial_early
from .parallel import search_process_full, search_process_early


class CPUArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        raise InputError("ARGUMENT_INVALID", message)


def build_parser():
    parser = CPUArgumentParser(description="CPU dictionary search")

    parser.add_argument("--input", required=True)
    parser.add_argument("--target", required=True)
    parser.add_argument(
        "--engine", choices=("serial", "process"), default="serial"
    )
    parser.add_argument(
        "--mode", choices=("full", "early"), default="full"
    )
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--chunk-size", type=int, default=256)
    parser.add_argument("--batch-size", type=int, default=1024)

    return parser


def validate_arguments(args):
    if not 1 <= args.workers <= 61:
        raise InputError(
            "ARGUMENT_INVALID",
            "workers must be from 1 to 61 on Windows",
        )

    if args.engine == "serial" and args.workers != 1:
        raise InputError(
            "ARGUMENT_INVALID",
            "serial engine requires workers=1",
        )

    if args.chunk_size <= 0 or args.batch_size <= 0:
        raise InputError(
            "ARGUMENT_INVALID",
            "chunk-size and batch-size must be positive",
        )


def run_search(args, candidates, target):
    if args.engine == "serial":
        if args.mode == "full":
            return search_serial_full(candidates, target)

        return search_serial_early(
            candidates, target, args.batch_size
        )

    if args.mode == "full":
        return search_process_full(
            candidates, target, args.workers, args.chunk_size
        )

    return search_process_early(
        candidates,
        target,
        args.workers,
        args.chunk_size,
        args.batch_size,
    )


def main(argv=None):
    try:
        args = build_parser().parse_args(argv)
        validate_arguments(args)

        total_start = perf_counter_ns()

        target = parse_target_hex(args.target)
        candidates = load_candidates(args.input)

        search_start = perf_counter_ns()
        first_index, processed_count = run_search(
            args, candidates, target
        )
        search_end = perf_counter_ns()

        result = {
            "found": first_index is not None,
            "first_index": first_index,
            "candidate_count": len(candidates),
            "processed_count": processed_count,
            "engine": args.engine,
            "mode": args.mode,
            "workers": args.workers,
            "chunk_size": (
                args.chunk_size if args.engine == "process" else None
            ),
            "batch_size": (
                args.batch_size if args.mode == "early" else None
            ),
            "search_ms": (search_end - search_start) / 1_000_000,
            "end_to_end_ms": (search_end - total_start) / 1_000_000,
            "timing_scope": {
                "search": (
                    "search call including pool creation and shutdown"
                    if args.engine == "process"
                    else "serial search call"
                ),
                "end_to_end": (
                    "target validation, file loading, input validation "
                    "and search; excludes argument parsing and JSON output"
                ),
            },
        }

        print(json.dumps(result, indent=2))
        return 0

    except ProjectError as exc:
        error = {
            "error": {
                "code": exc.code,
                "message": str(exc),
            }
        }
        print(json.dumps(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())