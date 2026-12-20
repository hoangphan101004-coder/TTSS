// Original implementation for A1; OpenCL C 1.2, FP64 accumulation.
#pragma OPENCL EXTENSION cl_khr_fp64 : enable
__kernel void dot_partial(__global const float *a,
                          __global const float *b,
                          __global double *out, uint n) {
    __local double scratch[MAX_L];
    uint lid = get_local_id(0);
    double sum = 0.0;
    // Each index belongs to exactly one work-item; inactive lanes still reach barriers.
    for (size_t i = get_global_id(0); i < n; i += get_global_size(0))
        sum += (double)a[i] * (double)b[i];
    scratch[lid] = sum;
    barrier(CLK_LOCAL_MEM_FENCE);
    for (uint step = get_local_size(0)/2; step > 0; step >>= 1) {
        if (lid < step) scratch[lid] += scratch[lid + step];
        barrier(CLK_LOCAL_MEM_FENCE);
    }
    if (lid == 0) out[get_group_id(0)] = scratch[0];
}
