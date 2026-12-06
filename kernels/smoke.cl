// One work-item per element; no barrier. uint arithmetic is modulo 2^32.
__kernel void vector_add(__global const uint *a, __global const uint *b,
                         const uint count, __global uint *out) {
    const size_t i = get_global_id(0);
    if (i >= count) return;
    out[i] = a[i] + b[i];
}
