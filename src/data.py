"""Strict JSONL input and contiguous buffers. No OpenCL dependency."""
import json
import re
import struct
from collections.abc import Sequence
from pathlib import Path

import numpy as np

from .errors import InputError
from .models import PackedBatch, UINT32_MAX, validate_candidate


def load_candidates(path: str | Path) -> list[bytes]:
    candidates = []
    line_number = 0
    try:
        with Path(path).open('r', encoding='utf-8', newline='') as stream:
            for line_number, line in enumerate(stream, 1):
                try:
                    # JSON parses CRLF/LF whitespace; never strip candidate content.
                    value = json.loads(line)
                    if not isinstance(value, str):
                        raise ValueError('Each line must contain one JSON string')
                    candidate = value.encode('ascii', errors='strict')
                    validate_candidate(candidate)
                except (ValueError, UnicodeError) as exc:
                    raise InputError('INPUT_INVALID', f'Line {line_number}: {exc}') from exc
                candidates.append(candidate)
    except UnicodeError as exc:
        raise InputError('INPUT_INVALID', f'Invalid UTF-8 near line {line_number + 1}') from exc
    except OSError as exc:
        raise InputError('INPUT_IO_ERROR', f'Cannot read {path}: {exc}') from exc
    return candidates


def parse_target_hex(text: str) -> bytes:
    if not isinstance(text, str) or re.fullmatch(r'[0-9a-fA-F]{64}', text) is None:
        raise InputError('TARGET_INVALID', 'Target must contain exactly 64 hex characters')
    return bytes.fromhex(text)


def check_buffer_sizes(count: int, payload_bytes: int, address_bits: int = 64) -> None:
    """Check arithmetic before allocating; device allocation budget is runtime work."""
    if address_bits not in (32, 64):
        raise InputError('ARGUMENT_INVALID', 'address_bits must be 32 or 64')
    if any(type(v) is not int or not 0 <= v <= UINT32_MAX for v in (count, payload_bytes)):
        raise InputError('MEMORY_LIMIT_EXCEEDED', 'Count/payload exceeds uint32 range')
    size_max = min(2**address_bits - 1, 2**(8 * struct.calcsize('P')) - 1)
    if max(payload_bytes, count * 4, count * 32) > size_max:
        raise InputError('MEMORY_LIMIT_EXCEEDED', 'Buffer size exceeds size_t range')


def pack_batch(candidates: Sequence[bytes], base_index: int = 0,
               byteorder: str = 'little', *, address_bits: int = 64) -> PackedBatch:
    if type(base_index) is not int or base_index < 0 or byteorder not in ('little', 'big'):
        raise InputError('ARGUMENT_INVALID', 'Invalid base_index or byteorder')
    count = len(candidates)
    check_buffer_sizes(count, 0, address_bits)
    total = 0
    for candidate in candidates:
        validate_candidate(candidate)
        total += len(candidate)
        check_buffer_sizes(count, total, address_bits)
    dtype = np.dtype('<u4' if byteorder == 'little' else '>u4')
    lengths = np.fromiter((len(c) for c in candidates), dtype=dtype, count=count)
    offsets = np.empty(count, dtype=dtype)
    offset = 0
    for i, length in enumerate(lengths):
        offsets[i] = offset
        offset += int(length)
    joined = b''.join(candidates)
    # Keep a physical byte for non-empty batches of empty candidates only.
    payload = np.frombuffer(joined if total or not count else b'\x00', dtype=np.uint8).copy()
    return PackedBatch(payload, offsets, lengths, count, base_index, total)
