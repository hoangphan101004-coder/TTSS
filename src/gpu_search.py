"""GPU-only single-block SHA-256 and deterministic batched dictionary search."""
import ctypes as ct
from pathlib import Path
from time import perf_counter_ns

import numpy as np

from .data import pack_batch
from .errors import InputError
from .models import validate_candidate
from .opencl_runtime import OpenCLRuntime, READ_ONLY

SOURCE = Path(__file__).resolve().parents[1] / 'kernels/sha256.cl'


def validate_request(candidates, batch_size, local_size, mode='full', target=None):
    if type(batch_size) is not int or batch_size < 1 or batch_size > 2**32-1:
        raise InputError('ARGUMENT_INVALID', 'batch_size must be a positive uint32')
    if local_size is not None and (type(local_size) is not int or local_size < 1):
        raise InputError('ARGUMENT_INVALID', 'local_size must be positive or auto')
    if mode not in ('full', 'early'):
        raise InputError('ARGUMENT_INVALID', 'mode must be full or early')
    if target is not None and (not isinstance(target, bytes) or len(target) != 32):
        raise InputError('TARGET_INVALID', 'Target must be exactly 32 bytes')
    for candidate in candidates:
        validate_candidate(candidate)


class GPUSession:
    def __init__(self, device):
        self.device = device
        self.runtime = OpenCLRuntime(device)

    def __enter__(self):
        start = perf_counter_ns()
        try:
            self.runtime.__enter__()
            source = SOURCE.read_text(encoding='utf-8')
            self.digest_kernel = self.runtime.build_kernel(source, 'sha256_digest')
            self.match_kernel = self.runtime.build_kernel(source, 'sha256_match')
        except BaseException as exc:
            self.runtime.close(exc)
            raise
        self.setup_ms = (perf_counter_ns()-start)/1e6
        return self

    def __exit__(self, kind, exception, traceback):
        return self.runtime.__exit__(kind, exception, traceback)

    def _inputs(self, candidates, base):
        runtime = self.runtime
        packed = pack_batch(candidates, base, 'little' if self.device.endian_little else 'big',
                            address_bits=self.device.address_bits)
        buffers, events = [], []
        for array in (packed.payload, packed.offsets, packed.lengths):
            buffer = runtime.buffer(array.nbytes, READ_ONLY)
            buffers.append(buffer)
            events.append(runtime.transfer(buffer, array))
        return buffers, events

    def hash_candidates(self, candidates, batch_size=65536, local_size=None):
        validate_request(candidates, batch_size, local_size)
        runtime = self.runtime
        runtime.launch_shape(self.digest_kernel, 0, local_size)
        results = []
        for base in range(0, len(candidates), batch_size):
            part = candidates[base:base+batch_size]
            with runtime.scope():
                inputs, _ = self._inputs(part, base)
                out = np.empty((len(part), 32), dtype=np.uint8)
                output = runtime.buffer(out.nbytes)
                for index, value in enumerate((*inputs, ct.c_uint32(len(part)), output)):
                    runtime.set_arg(self.digest_kernel, index, value)
                runtime.launch(self.digest_kernel, len(part), local_size)
                runtime.transfer(output, out, read=True)
                results.extend(row.tobytes() for row in out)
        return results

    def search(self, candidates, target, *, mode='full', batch_size=65536, local_size=None):
        start = perf_counter_ns()
        if not isinstance(target, bytes) or len(target) != 32:
            raise InputError('TARGET_INVALID', 'Target must be exactly 32 bytes')
        validate_request(candidates, batch_size, local_size, mode, target)
        runtime = self.runtime
        runtime.launch_shape(self.match_kernel, 0, local_size)
        match_index, examined = None, 0
        timing = dict(h2d_ms=0.0, kernel_ms=0.0, d2h_ms=0.0)
        with runtime.scope():
            target_buffer = None
            if candidates:
                target_array = np.frombuffer(target, dtype=np.uint8)
                target_buffer = runtime.buffer(32, READ_ONLY)
                timing['h2d_ms'] += runtime.event_ms(runtime.transfer(target_buffer, target_array))
            for base in range(0, len(candidates), batch_size):
                part = candidates[base:base+batch_size]
                with runtime.scope():
                    inputs, writes = self._inputs(part, base)
                    flags = np.empty(len(part), dtype=np.uint8)
                    output = runtime.buffer(flags.nbytes)
                    for index, value in enumerate((*inputs, ct.c_uint32(len(part)), target_buffer, output)):
                        runtime.set_arg(self.match_kernel, index, value)
                    event = runtime.launch(self.match_kernel, len(part), local_size)
                    read = runtime.transfer(output, flags, read=True)
                    timing['h2d_ms'] += sum(runtime.event_ms(e) for e in writes)
                    timing['kernel_ms'] += runtime.event_ms(event)
                    timing['d2h_ms'] += runtime.event_ms(read)
                    examined += len(part)
                    matches = np.flatnonzero(flags)
                    if matches.size and match_index is None:
                        match_index = base + int(matches[0])
                if mode == 'early' and match_index is not None:
                    break
        timing['search_ms'] = (perf_counter_ns()-start)/1e6
        return {'found': match_index is not None, 'match_index': match_index,
                'candidate_count': len(candidates), 'candidates_examined': examined,
                'mode': mode, 'batch_size': batch_size, 'local_size': local_size,
                'target_hex': target.hex(), 'correctness_verified': False, 'timing': timing}
