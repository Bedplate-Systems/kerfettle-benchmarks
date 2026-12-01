#include <cstdint>
#include <cstdlib>

// Compile with -fwrapv to match Kerfettle's modulo-2^32 addition.
extern "C" int32_t cpp_sum(const int32_t* values, int32_t n) {
    if (n < 0 || (n && !values)) std::abort();
    int32_t sum = 0;
    for (int32_t i = 0; i < n; ++i) sum += values[i];
    return sum;
}
