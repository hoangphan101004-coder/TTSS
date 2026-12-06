"""Check Python, NumPy and GPU discovery through the Windows OpenCL driver."""
import ctypes as ct
import json
import platform
import struct
import sys


def check():
    if sys.version_info[:2] != (3, 12) or struct.calcsize('P') != 8:
        raise RuntimeError('Can Python 3.12 x64')
    import numpy as np
    if np.__version__ != '2.3.5':
        raise RuntimeError('Can NumPy 2.3.5')
    cl = ct.WinDLL('OpenCL.dll')
    handle, uint, size = ct.c_void_p, ct.c_uint32, ct.c_size_t
    cl.clGetPlatformIDs.argtypes = [uint, ct.POINTER(handle), ct.POINTER(uint)]
    cl.clGetPlatformIDs.restype = ct.c_int32
    cl.clGetDeviceIDs.argtypes = [handle, ct.c_uint64, uint, ct.POINTER(handle), ct.POINTER(uint)]
    cl.clGetDeviceIDs.restype = ct.c_int32
    cl.clGetDeviceInfo.argtypes = [handle, uint, size, handle, ct.POINTER(size)]
    cl.clGetDeviceInfo.restype = ct.c_int32

    def require_ok(code):
        if code != 0:
            raise RuntimeError(f'OpenCL error: {code}')

    def info(device, key):
        length = size()
        require_ok(cl.clGetDeviceInfo(device, key, 0, None, ct.byref(length)))
        value = ct.create_string_buffer(length.value)
        require_ok(cl.clGetDeviceInfo(device, key, length.value, value, None))
        return value.value.decode('utf-8', errors='replace')

    count = uint()
    require_ok(cl.clGetPlatformIDs(0, None, ct.byref(count)))
    platforms = (handle * count.value)()
    require_ok(cl.clGetPlatformIDs(count.value, platforms, None))
    found = []
    for item in platforms:
        number = uint()
        code = cl.clGetDeviceIDs(item, 4, 0, None, ct.byref(number))  # CL_DEVICE_TYPE_GPU
        if code == -1:  # CL_DEVICE_NOT_FOUND
            continue
        require_ok(code)
        devices = (handle * number.value)()
        require_ok(cl.clGetDeviceIDs(item, 4, number.value, devices, None))
        for device in devices:
            found.append({'name': info(device, 0x102B),
                          'driver': info(device, 0x102D),
                          'opencl': info(device, 0x102F),
                          'opencl_c': info(device, 0x103D)})
    if not found:
        raise RuntimeError('Khong tim thay GPU OpenCL. Kiem tra driver NVIDIA.')
    print(json.dumps({'python': sys.version, 'executable': sys.executable,
                      'os': platform.platform(), 'numpy': np.__version__,
                      'gpu_devices': found,
                      'scope': 'Device discovery only; no kernel executed.'},
                     ensure_ascii=False, indent=2))


if __name__ == '__main__':
    try:
        check()
    except (OSError, RuntimeError, ImportError) as exc:
        print(f'Kiem tra that bai: {exc}', file=sys.stderr)
        sys.exit(1)
