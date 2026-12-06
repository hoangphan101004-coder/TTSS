"""Real GPU vector-add checks, padded output canaries and intentional build failure."""
import ctypes as ct
from pathlib import Path

import numpy as np

from .errors import OpenCLError
from .opencl_runtime import OpenCLRuntime, READ_ONLY

SMOKE_SOURCE = Path(__file__).resolve().parents[1] / 'kernels' / 'smoke.cl'
INVALID_SOURCE = '__kernel void deliberately_broken(__global uint *out) { out[0] = ; }'
CANARY = 0xD15EA5ED


def vector_case(runtime, kernel, count, local_size):
    global_size = runtime.launch_shape(kernel, count, local_size)
    if count == 0:
        assert runtime.launch(kernel, 0, local_size) is None
        return {'count': 0, 'global_size': 0, 'launched': False, 'matches_numpy': True,
                'canary_unchanged': True, 'timing_ms': {'h2d': 0, 'kernel': 0, 'd2h': 0}}
    dtype = np.dtype('<u4' if runtime.device.endian_little else '>u4')
    rng = np.random.default_rng(4000 + count)
    a = rng.integers(0, 2**32, size=count, dtype=np.uint32).astype(dtype)
    b = rng.integers(0, 2**32, size=count, dtype=np.uint32).astype(dtype)
    for i, (left, right) in enumerate(((0, 0), (2**32-1, 1), (2**31, 2**31), (1, 2**32-1))):
        if i < count:
            a[i], b[i] = left, right
    expected = np.add(a, b, dtype=np.uint32)
    # Guard every padded output slot plus eight slots past the NDRange.
    out = np.full(global_size + 8, CANARY, dtype=dtype)
    with runtime.scope():
        left, right = runtime.buffer(a.nbytes, READ_ONLY), runtime.buffer(b.nbytes, READ_ONLY)
        output = runtime.buffer(out.nbytes)
        writes = [runtime.transfer(left, a), runtime.transfer(right, b), runtime.transfer(output, out)]
        for index, value in enumerate((left, right, ct.c_uint32(count), output)):
            runtime.set_arg(kernel, index, value)
        event = runtime.launch(kernel, count, local_size)
        read = runtime.transfer(output, out, read=True)
        matches, canary = bool(np.array_equal(out[:count], expected)), bool(np.all(out[count:] == CANARY))
        timing = {'h2d': sum(runtime.event_ms(e) for e in writes),
                  'kernel': runtime.event_ms(event), 'd2h': runtime.event_ms(read)}
        if not matches or not canary:
            raise OpenCLError('SMOKE_MISMATCH', f'GPU/NumPy or canary mismatch at count {count}')
    return {'count': count, 'global_size': global_size, 'launched': True,
            'matches_numpy': matches, 'canary_unchanged': canary, 'timing_ms': timing}


def run_smoke(device, local_size=128):
    source = SMOKE_SOURCE.read_text(encoding='utf-8')
    runtime = OpenCLRuntime(device)
    with runtime:
        before = runtime.live_resource_count
        try:
            runtime.build_kernel(INVALID_SOURCE, 'deliberately_broken')
        except OpenCLError as exc:
            if exc.code != 'OPENCL_BUILD_ERROR' or not exc.build_log or exc.cleanup_errors:
                raise
            invalid_build = exc.to_dict()
        else:
            raise OpenCLError('SMOKE_MISMATCH', 'Deliberately invalid kernel unexpectedly built')
        if runtime.live_resource_count != before:
            raise OpenCLError('SMOKE_MISMATCH', 'Failed-build resource registry did not roll back')
        kernel = runtime.build_kernel(source, 'vector_add')
        limits = runtime.kernel_limits(kernel)
        runtime.launch_shape(kernel, 1, local_size)  # Validate L before creating test inputs.
        baseline = runtime.live_resource_count
        cases = [vector_case(runtime, kernel, n, local_size)
                 for n in (local_size-1, local_size, local_size+1)]
        if runtime.live_resource_count != baseline:
            raise OpenCLError('SMOKE_MISMATCH', 'Per-case resources were not released')
    return {'schema_version': 1, 'scope': 'OpenCL vector-add smoke; no SHA-256 or benchmark',
            'device': device.to_dict(), 'local_size': local_size, 'kernel_limits': limits,
            'cases': cases, 'intentional_build_failure': invalid_build,
            'failed_build_rollback_verified': True,
            'runtime_closed': runtime.closed, 'tracked_resources_after_close': runtime.live_resource_count,
            'passed': True}
