"""Host data contracts; device/runtime models will be added when implemented."""
from dataclasses import asdict, dataclass, field
from typing import TYPE_CHECKING

from .errors import InputError

if TYPE_CHECKING:
    import numpy as np

MAX_CANDIDATE_BYTES = 55
UINT32_MAX = 2**32 - 1


def validate_candidate(candidate: bytes) -> None:
    if not isinstance(candidate, bytes):
        raise InputError('INPUT_INVALID', 'Candidate must be bytes')
    if len(candidate) > MAX_CANDIDATE_BYTES or not candidate.isascii():
        raise InputError('INPUT_INVALID', 'Candidate must be ASCII, 0-55 bytes')


@dataclass(frozen=True)
class PackedBatch:
    payload: 'np.ndarray'
    offsets: 'np.ndarray'
    lengths: 'np.ndarray'
    count: int
    base_index: int
    payload_bytes: int


@dataclass(frozen=True)
class DeviceInfo:
    platform_index: int
    device_index: int
    platform_name: str
    name: str
    vendor: str
    driver: str
    opencl: str
    opencl_c: str
    available: bool
    compiler_available: bool
    endian_little: bool
    address_bits: int
    global_mem_bytes: int
    max_alloc_bytes: int
    max_work_group_size: int
    max_work_item_sizes: tuple[int, ...]
    profiling_timer_resolution_ns: int
    _platform_handle: int = field(repr=False)
    _device_handle: int = field(repr=False)

    def to_dict(self):
        return {key: value for key, value in asdict(self).items() if not key.startswith('_')}
