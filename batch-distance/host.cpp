#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>

using Kernel = int32_t(const double*, int32_t, const double*, int32_t, double*, int32_t);
extern "C" Kernel fill_squared_deltas, checked_squared_deltas, cpp_batch;

static void measure(int32_t count) {
    const int calls = (1 << 24) / count;
    std::vector<double> a(count), b(count), out(count), expected(count);
    uint32_t state = 17;
    auto coordinate = [&state]() {
        state = state * 1664525u + 1013904223u;
        return static_cast<int>(state >> 22) - 512;
    };
    for (int32_t i = 0; i < count; ++i) {
        const int x = coordinate(), y = coordinate();
        a[i] = x / 8.0;
        b[i] = y / 8.0;
        expected[i] = (x - y) * (x - y) / 64.0;
    }
    auto sample = [&](Kernel* kernel, int repeats) {
        std::fill(out.begin(), out.end(), -1.0);
        const auto start = std::chrono::steady_clock::now();
        for (int call = 0; call < repeats; ++call) {
            if (kernel(a.data(), count, b.data(), count, out.data(), count) != 0)
                std::exit(EXIT_FAILURE);
        }
        const auto elapsed = std::chrono::steady_clock::now() - start;
        if (out != expected) {
            std::fprintf(stderr, "Batch output mismatch for %d elements\n", count);
            std::exit(EXIT_FAILURE);
        }
        return std::chrono::duration<double, std::milli>(elapsed).count();
    };
    const struct { const char* name; Kernel* kernel; } variants[] = {
        {"Kerfettle for", fill_squared_deltas},
        {"Kerfettle while", checked_squared_deltas},
        {"C++", cpp_batch},
    };
    for (const auto& variant : variants) sample(variant.kernel, 1);
    // Each permutation is used twice, balancing all orders.
    constexpr int orders[][3] = {{0, 1, 2}, {1, 2, 0}, {2, 0, 1},
                                 {2, 1, 0}, {1, 0, 2}, {0, 2, 1}};
    for (int round = 0; round < 12; ++round) {
        for (int position = 0; position < 3; ++position) {
            const auto& variant = variants[orders[round % 6][position]];
            const double ms = sample(variant.kernel, calls);
            std::printf("%d,%d,%d,%d,%s,%.6f\n", count, calls, round + 1, position + 1,
                        variant.name, ms);
        }
    }
}

int main() {
    std::puts("elements,calls,pair,position,kernel,milliseconds");
    for (int32_t count = 1 << 8; count <= (1 << 22); count *= 4)
        measure(count);
}
