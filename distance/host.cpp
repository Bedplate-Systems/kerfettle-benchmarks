#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>

using Kernel = double(const double*, int32_t, const double*, int32_t, double);
extern "C" Kernel scaled_distance, cpp_distance;

static void measure(int32_t count) {
    constexpr int pairs = 10;
    constexpr int32_t elements_per_sample = 1 << 25;
    const int repeats = elements_per_sample / count;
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
            if (kernel(a.data(), count, b.data(), count, 0.5) != expected) {
                std::fprintf(stderr, "Distance mismatch for %d elements\n", count);
                std::exit(EXIT_FAILURE);
            }
        }
        return std::chrono::duration<double, std::milli>(
            std::chrono::steady_clock::now() - start).count();
    };
    sample(scaled_distance, 1);
    sample(cpp_distance, 1);
    for (int pair = 0; pair < pairs; ++pair) {
        for (int position = 0; position < 2; ++position) {
            const bool cpp = (pair + position) % 2;
            const double ms = sample(cpp ? cpp_distance : scaled_distance, repeats);
            std::printf("%d,%d,%d,%d,%s,%.6f\n", count, repeats, pair + 1, position + 1,
                        cpp ? "C++" : "Kerfettle", ms);
        }
    }
}

int main() {
    // Total input footprint spans 4 KiB to 256 MiB in steps of four.
    std::puts("elements,calls,pair,position,kernel,milliseconds");
    for (int32_t count = 1 << 8; count <= (1 << 24); count *= 4) {
        measure(count);
    }
}
