#include <cstdint>

extern "C" int32_t cpp_batch(const double* a, int32_t n, const double* b, int32_t m,
                             double* out, int32_t k) {
    if (n < 0 || m < 0 || k < 0 || (n && !a) || (m && !b) || (k && !out)) __builtin_trap();
    if (n != m || n != k) return 1;
    for (int32_t i = 0; i < n; ++i) {
        const double delta = a[i] - b[i];
        out[i] = delta * delta;
    }
    return 0;
}
