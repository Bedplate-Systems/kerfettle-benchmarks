#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>

using Kernel = double(const double*, int32_t, const double*, int32_t, double);
extern "C" Kernel scaled_distance, cpp_distance;

int main() {
    constexpr int32_t count = 1 << 20;
    constexpr int repeats = 32;
    std::vector<double> a(count), b(count);
    int64_t expected_units = 0;
    uint32_t state = 17;
    auto coordinate = [&state]() {
        state = state * 1664525u + 1013904223u;
        return static_cast<int>(state >> 22) - 512;
    };
    for (int32_t i = 0; i < count; ++i) {
        const int x = coordinate(), y = coordinate();
        a[i] = x / 8.0;
        b[i] = y / 8.0;
        expected_units += (x - y) * (x - y);
    }
    const double expected = expected_units / 128.0;
    auto sample = [&](Kernel* kernel, int calls) {
        const auto start = std::chrono::steady_clock::now();
        for (int call = 0; call < calls; ++call) {
            if (kernel(a.data(), count, b.data(), count, 0.5) != expected)
                std::exit(EXIT_FAILURE);
        }
        return std::chrono::duration<double, std::milli>(
            std::chrono::steady_clock::now() - start).count();
    };
    sample(scaled_distance, 1);
    sample(cpp_distance, 1);
    std::puts("pair,position,kernel,milliseconds");
    for (int pair = 0; pair < 10; ++pair) {
        for (int position = 0; position < 2; ++position) {
            const bool cpp = (pair + position) % 2;
            const double ms = sample(cpp ? cpp_distance : scaled_distance, repeats);
            std::printf("%d,%d,%s,%.6f\n", pair + 1, position + 1, cpp ? "C++" : "Kerfettle", ms);
        }
    }
}
