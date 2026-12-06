"""Fault injection tests are separate from the real NVIDIA integration tests."""
import ctypes as ct
import unittest
from unittest.mock import Mock, patch

import numpy as np

from src.errors import OpenCLError
from src.models import DeviceInfo
from src.opencl_runtime import H, OpenCLRuntime, list_gpu_devices, load_api
from src.smoke import INVALID_SOURCE, SMOKE_SOURCE, run_smoke, vector_case
from src.timing import elapsed_ms


def fake_device():
    return DeviceInfo(0, 0, 'fake platform', 'fake device', 'test', 'test', 'OpenCL 1.2',
                      'OpenCL C 1.2', True, True, True, 64, 4096, 2048, 256,
                      (256, 256, 64), 1, 1, 2)


def fake_api():
    api = Mock()
    api.clCreateContext.return_value = 11
    api.clCreateCommandQueue.return_value = 12
    api.clCreateBuffer.return_value = 13
    api.clFinish.return_value = 0
    for kind in ('Context', 'CommandQueue', 'Program', 'Kernel', 'MemObject', 'Event'):
        getattr(api, 'clRelease'+kind).return_value = 0
    return api


class RuntimeFaultTests(unittest.TestCase):
    def test_build_log_query_failure_preserves_build_error(self):
        api = fake_api()
        api.clCreateProgramWithSource.return_value = 14
        api.clBuildProgram.return_value = -11
        def clGetProgramBuildInfo(*args):
            return -30
        api.clGetProgramBuildInfo = clGetProgramBuildInfo
        with OpenCLRuntime(fake_device(), _api=api) as runtime:
            with self.assertRaises(OpenCLError) as captured:
                runtime.build_kernel(INVALID_SOURCE, 'deliberately_broken')
            self.assertEqual(captured.exception.opencl_code, -11)
            self.assertEqual(captured.exception.api, 'clBuildProgram')
            self.assertIn('unavailable', captured.exception.build_log)
            self.assertIn('-30', captured.exception.build_log)
            self.assertEqual(runtime.live_resource_count, 2)
            api.clReleaseProgram.assert_called_once()

    def test_event_wait_error_and_negative_execution_status(self):
        api = fake_api()
        with OpenCLRuntime(fake_device(), _api=api) as runtime:
            event = runtime._created(88, ct.c_int32(0), 'test event', 'Event')
            api.clWaitForEvents.return_value = -14
            with self.assertRaises(OpenCLError) as captured:
                runtime.wait(event)
            self.assertEqual(captured.exception.api, 'clWaitForEvents')
            api.clGetEventInfo.assert_not_called()
            api.clWaitForEvents.return_value = 0
            def status(handle, key, size, value, returned):
                ct.cast(value, ct.POINTER(ct.c_int32))[0] = -5
                return 0
            api.clGetEventInfo.side_effect = status
            with self.assertRaises(OpenCLError) as captured:
                runtime.event_ms(event)
            self.assertEqual(captured.exception.opencl_code, -5)
            api.clGetEventProfilingInfo.assert_not_called()

    def test_partial_enter_queue_failure_releases_context(self):
        api = fake_api()
        def fail_queue(context, device, properties, error):
            ct.cast(error, ct.POINTER(ct.c_int32))[0] = -5
            return None
        api.clCreateCommandQueue.side_effect = fail_queue
        runtime = OpenCLRuntime(fake_device(), _api=api)
        with self.assertRaises(OpenCLError) as error:
            runtime.__enter__()
        self.assertEqual(error.exception.opencl_code, -5)
        api.clReleaseContext.assert_called_once()
        api.clReleaseCommandQueue.assert_not_called()
        self.assertTrue(runtime.closed)
        self.assertEqual(runtime.live_resource_count, 0)

    def test_null_handle_on_success_rejected(self):
        api = fake_api()
        api.clCreateContext.return_value = None
        with self.assertRaisesRegex(OpenCLError, 'NULL'):
            with OpenCLRuntime(fake_device(), _api=api):
                self.fail('Invalid context accepted')
        api.clCreateCommandQueue.assert_not_called()

    def test_release_error_keeps_body_exception_and_continues(self):
        api = fake_api()
        api.clReleaseMemObject.return_value = -38
        original = ValueError('body failure')
        runtime = OpenCLRuntime(fake_device(), _api=api)
        with self.assertRaises(ValueError) as captured:
            with runtime:
                runtime.buffer(4)
                raise original
        self.assertIs(captured.exception, original)
        self.assertEqual(len(original.cleanup_errors), 1)
        api.clReleaseCommandQueue.assert_called_once()
        api.clReleaseContext.assert_called_once()
        runtime.close()
        api.clReleaseMemObject.assert_called_once()

    def test_cleanup_failure_alone_is_an_error(self):
        api = fake_api()
        api.clReleaseCommandQueue.return_value = -36
        with self.assertRaises(OpenCLError) as captured:
            with OpenCLRuntime(fake_device(), _api=api):
                pass
        self.assertEqual(captured.exception.code, 'OPENCL_CLEANUP_ERROR')
        api.clReleaseContext.assert_called_once()

    def test_finish_failure_does_not_prevent_releases(self):
        api = fake_api()
        api.clFinish.return_value = -5
        with self.assertRaises(OpenCLError) as captured:
            with OpenCLRuntime(fake_device(), _api=api):
                pass
        self.assertEqual(captured.exception.api, 'clFinish')
        api.clReleaseContext.assert_called_once()

    def test_scope_keeps_body_and_finish_errors(self):
        api = fake_api()
        with OpenCLRuntime(fake_device(), _api=api) as runtime:
            api.clFinish.side_effect = [-5, 0]
            with self.assertRaisesRegex(ValueError, 'body') as captured:
                with runtime.scope():
                    runtime.buffer(4)
                    raise ValueError('body')
            self.assertEqual(runtime.live_resource_count, 2)
            self.assertIn('clFinish', captured.exception.cleanup_errors[0])

    def test_foreign_closed_and_wrong_kind_handles(self):
        api = fake_api()
        with OpenCLRuntime(fake_device(), _api=api) as first:
            with OpenCLRuntime(fake_device(), _api=fake_api()) as second:
                buffer = first.buffer(4)
                with self.assertRaises(OpenCLError):
                    second.transfer(buffer, np.zeros(1, dtype=np.uint32))
                with self.assertRaises(OpenCLError):
                    first.transfer(first.context, np.zeros(1, dtype=np.uint32))
        with self.assertRaises(OpenCLError):
            first.transfer(buffer, np.zeros(1, dtype=np.uint32))

    def test_budget_and_invalid_transfers_rejected_before_api(self):
        api = fake_api()
        with OpenCLRuntime(fake_device(), _api=api) as runtime:
            for size in (0, -1, True, 2049):
                with self.subTest(size=size), self.assertRaises(OpenCLError):
                    runtime.buffer(size)
            api.clCreateBuffer.assert_not_called()
            buffer = runtime.buffer(2048)
            with self.assertRaises(OpenCLError):
                runtime.buffer(1)
            for array in (np.zeros(4, dtype=np.uint32), np.zeros(1024, dtype=np.uint32)[::2],
                          np.zeros(256, dtype=object)):
                with self.assertRaises(OpenCLError):
                    runtime.transfer(buffer, array)
            api.clEnqueueWriteBuffer.assert_not_called()

    def test_profiling_and_missing_dll(self):
        self.assertEqual(elapsed_ms(10, 1000010), 1)
        with self.assertRaises(ValueError):
            elapsed_ms(2, 1)
        with patch('src.opencl_runtime.ct.WinDLL', side_effect=OSError('missing')):
            with self.assertRaises(OpenCLError) as captured:
                load_api()
        self.assertEqual(captured.exception.code, 'OPENCL_UNAVAILABLE')

    def test_no_platform_and_no_gpu_are_distinct(self):
        api = fake_api()
        api.clGetPlatformIDs.return_value = -1001
        with self.assertRaises(OpenCLError) as captured:
            list_gpu_devices(_api=api)
        self.assertEqual(captured.exception.code, 'OPENCL_UNAVAILABLE')


class NvidiaIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            devices = list_gpu_devices()
        except OpenCLError as exc:
            if exc.code == 'OPENCL_UNAVAILABLE':
                raise unittest.SkipTest(str(exc)) from exc
            raise
        matches = [d for d in devices if 'NVIDIA' in d.vendor]
        if len(matches) != 1:
            raise unittest.SkipTest('Tests require exactly one NVIDIA GPU; use CLI for explicit selection')
        cls.device = matches[0]

    def test_boundary_smoke_build_log_and_cleanup(self):
        result = run_smoke(self.device, 128)
        self.assertTrue(result['passed'])
        self.assertEqual([c['count'] for c in result['cases']], [127, 128, 129])
        self.assertEqual([c['global_size'] for c in result['cases']], [128, 128, 256])
        self.assertTrue(all(c['matches_numpy'] and c['canary_unchanged'] for c in result['cases']))
        self.assertEqual(result['intentional_build_failure']['opencl_code'], -11)
        self.assertTrue(result['intentional_build_failure']['build_log'])
        self.assertTrue(result['runtime_closed'])
        self.assertEqual(result['tracked_resources_after_close'], 0)

    def test_sizes_auto_zero_invalid_and_scope_cleanup(self):
        runtime = OpenCLRuntime(self.device)
        with runtime:
            kernel = runtime.build_kernel(SMOKE_SOURCE.read_text(), 'vector_add')
            baseline = runtime.live_resource_count
            limits = runtime.kernel_limits(kernel)
            maximum = min(limits['max_work_group_size'], self.device.max_work_group_size,
                          self.device.max_work_item_sizes[0])
            for n, local in ((0, 128), (1, 1), (3, None), (257, None), (maximum+1, maximum)):
                with self.subTest(n=n, local=local):
                    result = vector_case(runtime, kernel, n, local)
                    self.assertTrue(result['matches_numpy'] and result['canary_unchanged'])
                    self.assertEqual(runtime.live_resource_count, baseline)
            for local in (0, -1, True, maximum+1):
                with self.subTest(local=local), self.assertRaises(OpenCLError):
                    runtime.launch(kernel, 129, local)
            with self.assertRaises(OpenCLError):
                runtime.launch(kernel, -1, 128)
            # Stress scoped release registration; this is not a physical VRAM leak measurement.
            for _ in range(8):
                vector_case(runtime, kernel, 129, 128)
                self.assertEqual(runtime.live_resource_count, baseline)
        runtime.close()
        self.assertEqual(runtime.live_resource_count, 0)

    def test_required_work_group_size(self):
        source = '''__attribute__((reqd_work_group_size(4,1,1)))
        __kernel void fixed_group(__global uint *out) { out[get_global_id(0)] = 7; }'''
        with OpenCLRuntime(self.device) as runtime:
            kernel = runtime.build_kernel(source, 'fixed_group')
            self.assertEqual(runtime.launch_shape(kernel, 5, 4), 8)
            for local in (None, 2, 8):
                with self.subTest(local=local), self.assertRaises(OpenCLError):
                    runtime.launch_shape(kernel, 5, local)

    def test_failed_build_then_missing_entry_then_valid_kernel(self):
        with OpenCLRuntime(self.device) as runtime:
            baseline = runtime.live_resource_count
            with self.assertRaises(OpenCLError) as captured:
                runtime.build_kernel(INVALID_SOURCE, 'deliberately_broken')
            self.assertTrue(captured.exception.build_log)
            self.assertEqual(runtime.live_resource_count, baseline)
            with self.assertRaises(OpenCLError) as captured:
                runtime.build_kernel(SMOKE_SOURCE.read_text(), 'missing_entry')
            self.assertEqual(captured.exception.api, 'clCreateKernel')
            self.assertEqual(runtime.live_resource_count, baseline)
            kernel = runtime.build_kernel(SMOKE_SOURCE.read_text(), 'vector_add')
            self.assertTrue(vector_case(runtime, kernel, 17, 16)['matches_numpy'])


if __name__ == '__main__':
    unittest.main()
