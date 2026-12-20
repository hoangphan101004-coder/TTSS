// Build on Windows x64 with scripts/build.ps1
#include <cstdint>
#include <omp.h>
#ifndef _OPENMP
#error Build with OpenMP enabled
#endif

extern "C" __declspec(dllexport)
double dot(const float* a, const float* b, std::int64_t n, int threads, int* actual) {
    double total = 0.0;
    if (threads == 0) {
        *actual = 1;
        for (std::int64_t i=0; i<n; ++i)
            total += double(a[i]) * double(b[i]);
        return total;
    }
    omp_set_dynamic(0);
    #pragma omp parallel num_threads(threads) reduction(+:total)
    {
        const int p = omp_get_num_threads();
        const int t = omp_get_thread_num();
        if (t==0) *actual = p;
        const std::int64_t end = n*(t+1)/p;
        for (std::int64_t i=n*t/p; i<end; ++i)
            total += double(a[i]) * double(b[i]);
    }
    return total;
}

