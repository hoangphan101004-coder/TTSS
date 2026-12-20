"""A1: sequential dot product and grid-stride OpenCL reduction.

Run from the repository root. GPU buffers and events are scoped per call;
context and compiled kernel are reused and timed separately by the runner.
"""
import math
from pathlib import Path
from time import perf_counter

import numpy as np

from .opencl_runtime import OpenCLRuntime, READ_ONLY, WRITE_ONLY, U


def validate(a, b):
    for value in (a, b):
        if (not isinstance(value, np.ndarray) or value.ndim != 1
                or value.dtype != np.float32 or not value.flags.c_contiguous):
            raise ValueError('Expected contiguous one-dimensional float32 arrays')
        if not np.isfinite(value).all():
            raise ValueError('NaN/Inf inputs are outside the experiment contract')
    if a.size != b.size or a.size > 2**32 - 1:
        raise ValueError('Lengths must match and fit uint32')


def sequential(a, b):
    """One Python thread, FP64 multiplication and left-to-right summation."""
    validate(a, b)
    return _sequential(a, b)


def _sequential(a, b):
    total = 0.0
    for x, y in zip(a, b):
        total += float(x) * float(y)
    return total


def oracle(a, b):
    """Independent accurate summation used for small numerical tests."""
    validate(a, b)
    return math.fsum(float(x) * float(y) for x, y in zip(a, b))


LOCAL_SIZES = (32, 64, 128, 256)


class GPUDot:
    def __init__(self, runtime):
        if not isinstance(runtime, OpenCLRuntime):
            raise TypeError('Expected an owned OpenCLRuntime')
        self.runtime = runtime
        source = (Path(__file__).resolve().parents[1]/'kernels/a1_dot.cl').read_text('utf-8')
        self.kernel = runtime.build_kernel(f'#define MAX_L {max(LOCAL_SIZES)}\n' + source, 'dot_partial')

    def run(self, a, b, local_size=128, groups=32):
        # Validate outside the timed region in benchmarks; also protect direct API calls.
        validate(a, b)
        return self._run_validated(a, b, local_size, groups)

    def _run_validated(self, a, b, local_size=128, groups=32):
        if (type(local_size) is not int or local_size not in LOCAL_SIZES
                or type(groups) is not int or not 1 <= groups <= 65536):
            raise ValueError('Unsupported local size or group count')
        rt = self.runtime
        start = perf_counter()
        if not a.size:
            return 0.0, dict(total_ms=(perf_counter()-start)*1000,
                             allocation_ms=0., h2d_ms=0., kernel_ms=0., d2h_ms=0., final_ms=0.)
        with rt.scope():
            allocation_start = perf_counter()
            ab = rt.buffer(a.nbytes, READ_ONLY)
            bb = rt.buffer(b.nbytes, READ_ONLY)
            partial = np.empty(groups, dtype=np.float64)
            ob = rt.buffer(partial.nbytes, WRITE_ONLY)
            allocation_ms = (perf_counter()-allocation_start)*1000
            writes = [rt.transfer(ab, a), rt.transfer(bb, b)]
            for index, value in enumerate((ab, bb, ob, U(a.size))):
                rt.set_arg(self.kernel, index, value)
            event = rt.launch(self.kernel, groups*local_size, local_size)
            read = rt.transfer(ob, partial, read=True)
            final_start = perf_counter()
            result = math.fsum(partial.tolist())
            final_ms = (perf_counter()-final_start)*1000
            timing = dict(allocation_ms=allocation_ms,
                          h2d_ms=sum(rt.event_ms(e) for e in writes),
                          kernel_ms=rt.event_ms(event), d2h_ms=rt.event_ms(read),
                          final_ms=final_ms)
        timing['total_ms'] = (perf_counter()-start)*1000
        return result, timing
