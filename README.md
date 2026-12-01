# Kerfettle benchmarks

The first workload is an integer recurrence modulo 2^32. Each compiler builds a kernel object. The same C harness links to each object, supplies runtime inputs and times the loop. A Python affine-transform reference validates boundary cases before sampling and checks every timed result.

## Batched squared differences · Windows x64

The kernels read two arrays of binary64 coordinates and write one squared difference per pair into a caller-owned buffer. The footprint includes both inputs and the output. Each sample computes 16,777,216 results. Ten pairs per size alternate execution order. Each sample starts with a reset output buffer. The harness checks every output element against an integer reference after the timed calls. GB/s counts logical reads and writes, including accesses served by cache.

| Input and output footprint | Calls per sample | Kerfettle ms, median (range) | C++ ms, median (range) | Kerfettle GB/s | C++ GB/s |
|---|---:|---:|---:|---:|---:|
| 6 KiB | 65,536 | 2.759 (2.655–3.720) | 2.964 (2.886–3.499) | 145.94 | 135.83 |
| 24 KiB | 16,384 | 2.299 (2.208–3.337) | 2.637 (2.582–3.157) | 175.14 | 152.70 |
| 96 KiB | 4,096 | 3.090 (3.044–4.178) | 3.146 (3.024–3.975) | 130.33 | 128.00 |
| 384 KiB | 1,024 | 4.729 (4.218–5.301) | 4.867 (4.256–5.602) | 85.14 | 82.74 |
| 1.5 MiB | 256 | 4.183 (3.605–5.356) | 3.772 (3.461–4.962) | 96.25 | 106.75 |
| 6 MiB | 64 | 4.171 (3.713–5.512) | 3.885 (3.623–4.648) | 96.54 | 103.63 |
| 24 MiB | 16 | 30.035 (22.327–38.716) | 31.927 (21.558–40.936) | 13.41 | 12.61 |
| 96 MiB | 4 | 35.629 (28.052–46.847) | 34.958 (28.416–46.962) | 11.30 | 11.52 |

Measured on AMD Ryzen 5 5500, Windows x64 build 26300, with Kerfettle 0.1.7 (5920378) and Clang++ 20.1.8 at O2, without fast math or link-time optimization. [All 160 samples](results/batch-distance-windows-x64.csv) · [Kerfettle kernel](batch-distance/kernel.kft) · [C++ reference](batch-distance/reference.cpp).

    kerfettle build batch-distance/kernel.kft --object -o kernel.o
    clang++ -O2 -ffp-contract=off -c batch-distance/reference.cpp -o reference.o
    clang++ -O2 batch-distance/host.cpp kernel.o reference.o -o batch-distance.exe
    ./batch-distance.exe > batch.csv
    python distance/report.py --batch batch.csv

## Squared distance of coordinate buffers · Windows x64

One CPU thread computes half the sum of squared coordinate differences over identical `f64` buffers. The footprint is the combined size of both input arrays. Every sample processes 33,554,432 coordinate pairs by rereading the buffers. The number of calls varies with footprint. Ten pairs per size alternate which implementation runs first, after one warm-up call each.

| Input footprint | Calls per sample | Kerfettle ms, median (range) | C++ ms, median (range) | Kerfettle GB/s | C++ GB/s |
|---|---:|---:|---:|---:|---:|
| 4 KiB | 131,072 | 21.991 (21.844–22.276) | 21.806 (21.752–21.884) | 24.41 | 24.62 |
| 16 KiB | 32,768 | 23.542 (23.443–24.027) | 23.562 (23.431–23.834) | 22.81 | 22.79 |
| 64 KiB | 8,192 | 23.863 (23.743–24.078) | 23.794 (23.756–24.271) | 22.50 | 22.56 |
| 256 KiB | 2,048 | 23.956 (23.852–24.297) | 23.963 (23.863–24.386) | 22.41 | 22.40 |
| 1 MiB | 512 | 24.099 (24.050–24.192) | 24.083 (23.928–24.251) | 22.28 | 22.29 |
| 4 MiB | 128 | 24.068 (23.949–24.540) | 24.100 (24.045–24.422) | 22.31 | 22.28 |
| 16 MiB | 32 | 26.017 (25.798–26.453) | 26.308 (25.859–27.488) | 20.64 | 20.41 |
| 64 MiB | 8 | 27.844 (27.353–28.701) | 27.519 (26.840–28.755) | 19.28 | 19.51 |
| 256 MiB | 2 | 27.774 (27.110–31.613) | 27.658 (26.903–29.811) | 19.33 | 19.41 |

GB/s divides the total logical input bytes read by the median duration. Repeated reads may be served from cache. These rates include arithmetic, bounds checks, call overhead, and validation of returned values. Allocation and input generation precede timing. The harness independently computes the expected value with integer arithmetic. Coordinates are multiples of 1/8, and every intermediate sum for this dataset is exactly representable in binary64.

Measured on AMD Ryzen 5 5500 (12 logical CPUs), Windows x64 build 26300. Kerfettle 0.1.6 (12be367) and Clang++ 20.1.8 target x86_64-pc-windows-msvc at O2, without fast math or link-time optimization. [All 180 samples in execution order](results/distance-sizes-windows-x64.csv) · [Earlier standalone 16 MiB run](results/distance-windows-x64.csv) · [Kerfettle kernel](distance/kernel.kft) · [C++ kernel](distance/reference.cpp).

To reproduce with these compilers on PATH, run from the repository root in an x64 developer shell:

    kerfettle build distance/kernel.kft --object -o kernel.o
    clang++ -O2 -ffp-contract=off -c distance/reference.cpp -o reference.o
    clang++ -O2 distance/host.cpp kernel.o reference.o -o distance-bench.exe
    ./distance-bench.exe > distance.csv
    python distance/report.py distance.csv

## Arithmetic benchmark · Windows x64

Five timed runs of the same 32-bit recurrence per compiler. Each run starts at 17 and makes 20,000 calls of 100,003 steps. All outputs passed an independent modular-arithmetic reference. Lower elapsed times indicate shorter runs.

| Compiler | Median, ms | Range, ms | Compile, ms¹ | Object, bytes | Executable, bytes |
|---|---:|---:|---:|---:|---:|
| Kerfettle | 237 | 237–239 | 105.0 | 494 | 142,848 |
| C | 243 | 239–248 | 68.4 | 494 | 142,848 |
| C++ | 243 | 239–299 | 88.9 | 494 | 142,848 |
| Rust | 248 | 243–262 | 151.3 | 498 | 142,848 |
| Zig | 256 | 244–296 | 160.9 | 1,580 | 142,848 |

¹ One kernel-to-object compilation, excluding linking. All executables include the same C timing harness. Host: AMD64 Family 25 Model 80 Stepping 0, AuthenticAMD, 12 logical CPUs. Toolchains: Kerfettle 0.1.3, Clang 20.1.8 (also the Kerfettle backend), Rust 1.97.1 and Zig 0.14.1. The JSON records optimization flags and all five samples. The optimizer may simplify the recurrence; these results cover this workload on this host.

[Browse raw measurements](results/windows-x64.json).

## Reproduce the measurements

### Zero-copy CPU buffer

A C++ host passes the same 4 MiB buffer to Kerfettle and C++ without copying. Each sample sums 1,048,576 i32 values 256 times, checks every result, and alternates implementation order across seven samples. Median time on the Windows x64 host above was **11.107 ms for Kerfettle** and **11.190 ms for C++**. The ranges overlap. These warm-buffer measurements cover a single CPU kernel. [Raw samples](results/slices-windows-x64.csv).

Use Kerfettle 0.1.5 (d137602) and Clang 20.1.8 on x64 in a developer shell. Build separate translation units without LTO:

    kerfettle build slices/sum.kft --object -o kernel.o
    clang++ -O2 -fwrapv -c slices/reference.cpp -o reference.o
    clang++ -O2 slices/host.cpp kernel.o reference.o -o slice-bench.exe
    ./slice-bench.exe

### Scalar recurrence

Use a host x64 developer shell with Clang, Rust, Zig 0.14.1 and Python on PATH. Set KERFETTLE_CLANG if necessary. Build Kerfettle with cargo build --release --locked at revision 101606477366b50003e5a636089b9c7d0a4d47d6. From this directory run:

    python run.py --kerfettle /absolute/path/to/kerfettle --out raw.json

The JSON contains each build/link command, runtime arguments (seed, steps per call, repeats), raw clock samples, compiler wall time, object and executable bytes, versions and host information. Temporary object paths change between runs. On Windows the C runtime clock measures elapsed time. On Unix it measures process CPU time. Compare within one host. Zig ReleaseFast and the other compilers' O2 settings are recorded separately. Optimizers may simplify the recurrence. These samples cannot establish a general language speed ranking.

## License

[Apache License 2.0](LICENSE).
