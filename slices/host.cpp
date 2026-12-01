#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>

extern "C" int32_t slice_sum(const int32_t*, int32_t);
extern "C" int32_t cpp_sum(const int32_t*, int32_t);
using Kernel = int32_t (*)(const int32_t*, int32_t);

int main() {
    constexpr int n = 1 << 20;
    std::vector<int32_t> input(n);
    uint32_t expected = 0;
    for (int i = 0; i < n; ++i) {
        input[i] = (i * 13 % 1021) - 103;
        expected += static_cast<uint32_t>(input[i]);
    }
    auto measure = [&](Kernel kernel) {
        const auto start = std::chrono::steady_clock::now();
        for (int j = 0; j < 256; ++j)
            if (static_cast<uint32_t>(kernel(input.data(), n)) != expected) std::abort();
        return std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - start).count();
    };
    for (Kernel kernel : {cpp_sum, slice_sum})
        if (static_cast<uint32_t>(kernel(input.data(), n)) != expected) return 1;
    std::puts("sample,kerfettle_ms,cpp_ms");
    for (int i = 0; i < 7; ++i) {
        double k, c;
        if (i % 2) { c = measure(cpp_sum); k = measure(slice_sum); }
        else { k = measure(slice_sum); c = measure(cpp_sum); }
        std::printf("%d,%.3f,%.3f\n", i+1, k, c);
    }
}
