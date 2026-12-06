"""Owned OpenCL 1.2 resources, checked ctypes ABI and synchronous transfers."""
from contextlib import contextmanager
import ctypes as ct
from dataclasses import dataclass

import numpy as np

from .errors import OpenCLError
from .models import DeviceInfo
from .timing import elapsed_ms

H, U, I, Z, B = ct.c_void_p, ct.c_uint32, ct.c_int32, ct.c_size_t, ct.c_uint64
PH, PU, PZ = ct.POINTER(H), ct.POINTER(U), ct.POINTER(Z)
READ_WRITE, WRITE_ONLY, READ_ONLY = 1, 2, 4


def require_ok(code, api):
    if code != 0:
        raise OpenCLError('OPENCL_API_ERROR', f'{api} failed: {code}', api=api, opencl_code=code)


def load_api():
    try:
        cl = ct.WinDLL('OpenCL.dll')
    except (OSError, AttributeError) as exc:
        raise OpenCLError('OPENCL_UNAVAILABLE', f'Cannot load OpenCL.dll: {exc}') from exc
    # Callback parameters are NULL in this synchronous implementation.
    signatures = {
        'clGetPlatformIDs': ([U, PH, PU], I),
        'clGetPlatformInfo': ([H, U, Z, H, PZ], I),
        'clGetDeviceIDs': ([H, B, U, PH, PU], I),
        'clGetDeviceInfo': ([H, U, Z, H, PZ], I),
        'clCreateContext': ([ct.POINTER(ct.c_ssize_t), U, PH, H, H, ct.POINTER(I)], H),
        'clCreateCommandQueue': ([H, H, B, ct.POINTER(I)], H),
        'clCreateProgramWithSource': ([H, U, ct.POINTER(ct.c_char_p), PZ, ct.POINTER(I)], H),
        'clBuildProgram': ([H, U, PH, ct.c_char_p, H, H], I),
        'clGetProgramBuildInfo': ([H, H, U, Z, H, PZ], I),
        'clCreateKernel': ([H, ct.c_char_p, ct.POINTER(I)], H),
        'clCreateBuffer': ([H, B, Z, H, ct.POINTER(I)], H),
        'clSetKernelArg': ([H, U, Z, H], I),
        'clGetKernelWorkGroupInfo': ([H, H, U, Z, H, PZ], I),
        'clEnqueueWriteBuffer': ([H, H, U, Z, Z, H, U, PH, PH], I),
        'clEnqueueReadBuffer': ([H, H, U, Z, Z, H, U, PH, PH], I),
        'clEnqueueNDRangeKernel': ([H, H, U, PZ, PZ, PZ, U, PH, PH], I),
        'clWaitForEvents': ([U, PH], I),
        'clGetEventInfo': ([H, U, Z, H, PZ], I),
        'clGetEventProfilingInfo': ([H, U, Z, H, PZ], I),
        'clFinish': ([H], I),
    }
    for kind in ('Context', 'CommandQueue', 'Program', 'Kernel', 'MemObject', 'Event'):
        signatures[f'clRelease{kind}'] = ([H], I)
    try:
        for name, (args, result) in signatures.items():
            function = getattr(cl, name)
            function.argtypes, function.restype = args, result
    except AttributeError as exc:
        raise OpenCLError('OPENCL_UNAVAILABLE', f'Missing OpenCL 1.2 API: {exc}') from exc
    return cl


def _text_query(function, args):
    size = Z()
    require_ok(function(*args, 0, None, ct.byref(size)), function.__name__)
    if not size.value:
        return ''
    value = ct.create_string_buffer(size.value)
    require_ok(function(*args, size.value, value, None), function.__name__)
    return value.value.decode('utf-8', errors='replace').strip()


def _device_scalar(cl, device, key, dtype):
    result = dtype()
    require_ok(cl.clGetDeviceInfo(device, key, ct.sizeof(result), ct.byref(result), None), 'clGetDeviceInfo')
    return result.value


def list_gpu_devices(*, _api=None) -> list[DeviceInfo]:
    cl = _api if _api is not None else load_api()
    count = U()
    code = cl.clGetPlatformIDs(0, None, ct.byref(count))
    if code == -1001 or (code == 0 and count.value == 0):
        raise OpenCLError('OPENCL_UNAVAILABLE', 'No OpenCL platform found', api='clGetPlatformIDs', opencl_code=code)
    require_ok(code, 'clGetPlatformIDs')
    platforms = (H * count.value)()
    require_ok(cl.clGetPlatformIDs(count.value, platforms, None), 'clGetPlatformIDs')
    result = []
    for platform_index, platform in enumerate(platforms):
        count = U()
        code = cl.clGetDeviceIDs(platform, 4, 0, None, ct.byref(count))
        if code == -1 or (code == 0 and count.value == 0):
            continue
        require_ok(code, 'clGetDeviceIDs')
        devices = (H * count.value)()
        require_ok(cl.clGetDeviceIDs(platform, 4, count.value, devices, None), 'clGetDeviceIDs')
        for device_index, device in enumerate(devices):
            def scalar(key, dtype=U):
                return _device_scalar(cl, device, key, dtype)
            def text(key):
                return _text_query(cl.clGetDeviceInfo, (device, key))
            dimensions = scalar(0x1003)
            sizes = (Z * dimensions)()
            require_ok(cl.clGetDeviceInfo(device, 0x1005, ct.sizeof(sizes), sizes, None), 'clGetDeviceInfo')
            result.append(DeviceInfo(
                platform_index, device_index, _text_query(cl.clGetPlatformInfo, (platform, 0x0902)),
                text(0x102B), text(0x102C), text(0x102D), text(0x102F), text(0x103D),
                bool(scalar(0x1027)), bool(scalar(0x1028)), bool(scalar(0x1026)), scalar(0x100D),
                scalar(0x101F, B), scalar(0x1010, B), scalar(0x1004, Z), tuple(sizes),
                scalar(0x1025, Z), platform, device))
    return result


def select_device(platform_index: int, device_index: int) -> DeviceInfo:
    if any(type(i) is not int or i < 0 for i in (platform_index, device_index)):
        raise OpenCLError('CONFIG_UNSUPPORTED', 'Device indices must be nonnegative integers')
    for device in list_gpu_devices():
        if (device.platform_index, device.device_index) == (platform_index, device_index):
            return device
    raise OpenCLError('DEVICE_NOT_FOUND', f'No GPU at platform {platform_index}, device {device_index}')


@dataclass
class Resource:
    handle: H
    release_api: str
    owner: object
    nbytes: int = 0


class OpenCLRuntime:
    def __init__(self, device: DeviceInfo, *, _api=None):
        self.device = device
        self.api = _api if _api is not None else load_api()
        self._resources = []
        self.context = self.queue = None
        self.closed = False

    @property
    def live_resource_count(self):
        return len(self._resources)

    def _handle(self, resource, kind=None):
        if (self.closed or not isinstance(resource, Resource) or resource.owner is not self
                or not resource.handle.value or (kind and resource.release_api != f'clRelease{kind}')):
            raise OpenCLError('CONFIG_UNSUPPORTED', 'Closed, foreign or incorrect resource type')
        return resource.handle

    def _created(self, handle, error, api, kind, nbytes=0):
        require_ok(error.value, api)
        if not handle:
            raise OpenCLError('OPENCL_API_ERROR', f'{api} returned NULL on success', api=api)
        resource = Resource(H(handle), f'clRelease{kind}', self, nbytes)
        self._resources.append(resource)
        return resource

    def __enter__(self):
        if self.closed or self.context is not None:
            raise OpenCLError('CONFIG_UNSUPPORTED', 'Runtime cannot be entered twice')
        if not self.device.available or not self.device.compiler_available:
            raise OpenCLError('DEVICE_UNSUPPORTED', 'Device or OpenCL compiler unavailable')
        error = I()
        devices = (H * 1)(self.device._device_handle)
        properties = (ct.c_ssize_t * 3)(0x1084, self.device._platform_handle, 0)  # CL_CONTEXT_PLATFORM
        try:
            self.context = self._created(self.api.clCreateContext(properties, 1, devices, None, None, ct.byref(error)),
                                         error, 'clCreateContext', 'Context')
            self.queue = self._created(self.api.clCreateCommandQueue(self.context.handle, devices[0], 2, ct.byref(error)),
                                       error, 'clCreateCommandQueue', 'CommandQueue')
        except BaseException as exc:
            self.close(exc)
            raise
        return self

    def __exit__(self, kind, exception, traceback):
        self.close(exception)
        return False

    def _release_since(self, mark, original=None):
        errors = []
        while len(self._resources) > mark:
            resource = self._resources.pop()
            handle = resource.handle
            resource.handle = H()  # Never retry a release whose outcome may be unknown.
            try:
                require_ok(getattr(self.api, resource.release_api)(handle), resource.release_api)
            except Exception as exc:
                errors.append(str(exc))
        if errors:
            if original is not None:
                if not hasattr(original, 'cleanup_errors'):
                    original.cleanup_errors = []
                original.cleanup_errors.extend(errors)
                original.add_note('OpenCL cleanup errors: ' + '; '.join(errors))
            else:
                error = OpenCLError('OPENCL_CLEANUP_ERROR', '; '.join(errors))
                error.cleanup_errors = errors
                raise error

    def close(self, original=None):
        if self.closed:
            return
        finish_error = None
        if self.queue is not None and self.queue.handle.value:
            try:
                require_ok(self.api.clFinish(self.queue.handle), 'clFinish')
            except Exception as exc:
                finish_error = exc
        try:
            self._release_since(0, original if original is not None else finish_error)
        finally:
            self.closed = True
        if finish_error is not None:
            if original is not None:
                original.add_note(f'Queue finish failed during cleanup: {finish_error}')
                if not hasattr(original, 'cleanup_errors'):
                    original.cleanup_errors = []
                original.cleanup_errors.append(str(finish_error))
            else:
                raise finish_error

    @contextmanager
    def scope(self):
        """Release per-operation resources without destroying session program/kernel."""
        self._handle(self.queue, 'CommandQueue')
        mark = len(self._resources)
        try:
            yield
        except BaseException as exc:
            try:
                require_ok(self.api.clFinish(self.queue.handle), 'clFinish')
            except Exception as finish:
                exc.add_note(f'Queue finish failed: {finish}')
                if not hasattr(exc, 'cleanup_errors'):
                    exc.cleanup_errors = []
                exc.cleanup_errors.append(str(finish))
            self._release_since(mark, exc)
            raise
        else:
            # launch and transfers are synchronous; still finish before scoped release.
            original = None
            try:
                require_ok(self.api.clFinish(self.queue.handle), 'clFinish')
            except Exception as exc:
                original = exc
            self._release_since(mark, original)
            if original is not None:
                raise original

    def build_kernel(self, source: str, name: str) -> Resource:
        self._handle(self.context, 'Context')
        mark = len(self._resources)
        try:
            raw = source.encode('utf-8')
            sources = (ct.c_char_p * 1)(raw)
            lengths = (Z * 1)(len(raw))
            error = I()
            program = self._created(self.api.clCreateProgramWithSource(self.context.handle, 1, sources, lengths, ct.byref(error)),
                                    error, 'clCreateProgramWithSource', 'Program')
            devices = (H * 1)(self.device._device_handle)
            code = self.api.clBuildProgram(program.handle, 1, devices, b'-cl-std=CL1.2', None, None)
            if code != 0:
                failure = OpenCLError('OPENCL_BUILD_ERROR', f'Build failed on {self.device.name}: {code}; -cl-std=CL1.2',
                                      api='clBuildProgram', opencl_code=code)
                try:
                    failure.build_log = _text_query(self.api.clGetProgramBuildInfo,
                                                    (program.handle, devices[0], 0x1183))
                except Exception as log_error:
                    failure.add_note(f'Cannot read build log: {log_error}')
                    failure.build_log = f'[build log unavailable: {log_error}]'
                raise failure
            kernel = self._created(self.api.clCreateKernel(program.handle, name.encode('ascii'), ct.byref(error)),
                                   error, 'clCreateKernel', 'Kernel')
            return kernel
        except BaseException as exc:
            self._release_since(mark, exc)
            raise

    def kernel_limits(self, kernel):
        handle = self._handle(kernel, 'Kernel')
        maximum, required = Z(), (Z * 3)()
        for key, output in ((0x11B0, maximum), (0x11B1, required)):
            require_ok(self.api.clGetKernelWorkGroupInfo(handle, self.device._device_handle, key,
                       ct.sizeof(output), ct.byref(output), None), 'clGetKernelWorkGroupInfo')
        return {'max_work_group_size': maximum.value, 'compile_work_group_size': tuple(required)}

    def launch_shape(self, kernel, count, local_size):
        if type(count) is not int or count < 0:
            raise OpenCLError('CONFIG_UNSUPPORTED', 'Count must be a nonnegative integer')
        limits = self.kernel_limits(kernel)
        required = limits['compile_work_group_size']
        if local_size is None:
            if any(required):
                raise OpenCLError('CONFIG_UNSUPPORTED', 'Kernel requires an explicit local size')
            global_size = count
        else:
            maximum = min(self.device.max_work_group_size, self.device.max_work_item_sizes[0], limits['max_work_group_size'])
            if (type(local_size) is not int or not 1 <= local_size <= maximum
                    or (any(required) and required != (local_size, 1, 1))):
                raise OpenCLError('CONFIG_UNSUPPORTED', f'Unsupported local size {local_size}; maximum {maximum}, required {required}')
            global_size = ((count + local_size - 1)//local_size)*local_size
        if global_size > min(2**self.device.address_bits-1, 2**(8*ct.sizeof(Z))-1):
            raise OpenCLError('CONFIG_UNSUPPORTED', 'Global size exceeds size_t range')
        return global_size

    def buffer(self, nbytes: int, flags=READ_WRITE):
        self._handle(self.context, 'Context')
        allocated = sum(r.nbytes for r in self._resources)
        maximum = min(self.device.max_alloc_bytes, 2**self.device.address_bits-1, 2**(8*ct.sizeof(Z))-1)
        if (type(nbytes) is not int or nbytes <= 0 or nbytes > maximum
                or allocated + nbytes > self.device.global_mem_bytes//2):
            raise OpenCLError('CONFIG_UNSUPPORTED', 'Buffer exceeds allocation/address/budget limits or is empty')
        error = I()
        return self._created(self.api.clCreateBuffer(self.context.handle, flags, nbytes, None, ct.byref(error)),
                             error, 'clCreateBuffer', 'MemObject', nbytes)

    def set_arg(self, kernel, index, value):
        handle = self._handle(kernel, 'Kernel')
        argument = self._handle(value, 'MemObject') if isinstance(value, Resource) else value
        if not isinstance(argument, (H, U)):
            raise OpenCLError('CONFIG_UNSUPPORTED', 'Kernel argument must be a buffer or uint32 scalar')
        require_ok(self.api.clSetKernelArg(handle, index, ct.sizeof(argument), ct.byref(argument)), 'clSetKernelArg')

    def _event(self, code, handle, api):
        require_ok(code, api)
        return self._created(handle.value, I(0), api, 'Event')

    def transfer(self, buffer, array: np.ndarray, *, read=False):
        handle = self._handle(buffer, 'MemObject')
        self._handle(self.queue, 'CommandQueue')
        if (not isinstance(array, np.ndarray) or not array.flags.c_contiguous
                or array.nbytes != buffer.nbytes or array.dtype.hasobject
                or (read and not array.flags.writeable)):
            raise OpenCLError('CONFIG_UNSUPPORTED', 'Transfer requires a matching contiguous plain array')
        event = H()
        name = 'clEnqueueReadBuffer' if read else 'clEnqueueWriteBuffer'
        code = getattr(self.api, name)(self.queue.handle, handle, 1, 0, array.nbytes,
                                      array.ctypes.data, 0, None, ct.byref(event))
        return self._event(code, event, name)

    def launch(self, kernel, count, local_size=None):
        self._handle(self.queue, 'CommandQueue')
        global_size = self.launch_shape(kernel, count, local_size)
        if count == 0:
            return None
        event = H()
        global_array = (Z * 1)(global_size)
        local_array = None if local_size is None else (Z * 1)(local_size)
        code = self.api.clEnqueueNDRangeKernel(self.queue.handle, kernel.handle, 1, None,
                                             global_array, local_array, 0, None, ct.byref(event))
        resource = self._event(code, event, 'clEnqueueNDRangeKernel')
        self.wait(resource)
        return resource

    def wait(self, event):
        handle = self._handle(event, 'Event')
        events = (H * 1)(handle.value)
        require_ok(self.api.clWaitForEvents(1, events), 'clWaitForEvents')
        status = I()
        require_ok(self.api.clGetEventInfo(handle, 0x11D3, ct.sizeof(status), ct.byref(status), None), 'clGetEventInfo')
        if status.value != 0:
            raise OpenCLError('OPENCL_API_ERROR', f'Event is not complete: {status.value}',
                              api='clGetEventInfo', opencl_code=status.value)

    def event_ms(self, event):
        self.wait(event)
        values = []
        for key in (0x1282, 0x1283):
            value = B()
            require_ok(self.api.clGetEventProfilingInfo(event.handle, key, ct.sizeof(value), ct.byref(value), None),
                       'clGetEventProfilingInfo')
            values.append(value.value)
        try:
            return elapsed_ms(*values)
        except ValueError as exc:
            raise OpenCLError('OPENCL_API_ERROR', str(exc), api='clGetEventProfilingInfo') from exc
