#include <cstdint>

extern "C" double cpp_distance(const double* a, int32_t n, const double* b, int32_t m, double scale) {
    if (n < 0 || m < 0 || (n && !a) || (m && !b)) __builtin_trap();
    double sum = 0.0;
    for (int32_t i = 0; i < n; ++i) {
        if (i >= m) __builtin_trap();
        const double delta = a[i] - b[i];
        sum += delta * delta;
    }
    return scale * sum;
}
