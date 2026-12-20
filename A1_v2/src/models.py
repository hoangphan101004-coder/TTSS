"""Device capabilities needed by the A1 OpenCL backend."""
from dataclasses import asdict, dataclass, field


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
