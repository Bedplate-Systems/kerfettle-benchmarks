# Kerfettle benchmarks

The first workload is an integer recurrence modulo 2^32. Each compiler builds a kernel object. The same C harness links to each object, supplies runtime inputs and times the loop. A Python affine-transform reference validates boundary cases before sampling and checks every timed result.

The [performance guide](https://bedplate-systems.github.io/kerfettle-docs/performance/) explains how to interpret and reproduce these measurements.

## Batched squared differences · Windows x64

The kernels read two arrays of binary64 coordinates and write one squared difference per pair into a caller-owned buffer. The footprint includes both inputs and the output. Each sample computes 16,777,216 results. Twelve rounds per footprint balance all six execution orders of Kerfettle `for`, Kerfettle `while`, and C++. Each sample starts with a reset output buffer. The harness checks every output element against an integer reference after the timed calls.

| Input and output footprint | Calls per sample | Kerfettle for ms, median (range) | Kerfettle while ms, median (range) | C++ ms, median (range) | While / for median |
|---|---:|---:|---:|---:|---:|
| 6 KiB | 65,536 | 2.640 (2.494–3.738) | 2.626 (2.507–3.107) | 3.069 (2.995–4.552) | 0.99× |
| 24 KiB | 16,384 | 2.232 (2.212–3.405) | 2.218 (2.187–3.583) | 2.698 (2.635–3.598) | 0.99× |
| 96 KiB | 4,096 | 3.327 (3.116–4.321) | 3.288 (3.119–4.140) | 3.203 (3.120–4.860) | 0.99× |
| 384 KiB | 1,024 | 4.779 (4.368–5.678) | 4.932 (4.379–6.428) | 4.539 (4.349–5.694) | 1.03× |
| 1.5 MiB | 256 | 5.130 (4.383–6.884) | 5.680 (4.531–6.678) | 4.984 (4.479–6.054) | 1.11× |
| 6 MiB | 64 | 5.574 (4.952–6.540) | 5.632 (4.900–6.747) | 5.555 (4.875–6.688) | 1.01× |
| 24 MiB | 16 | 24.736 (19.469–32.478) | 24.193 (19.953–28.554) | 23.343 (19.272–26.734) | 0.98× |
| 96 MiB | 4 | 31.363 (29.235–32.862) | 31.344 (29.597–34.425) | 31.036 (29.739–34.002) | 1.00× |

Measured on AMD Ryzen 5 5500, Windows x64 build 26300, with Kerfettle 0.1.8 (9e418b0) and Clang++ 20.1.8 at O2, without fast math or link-time optimization. Both Kerfettle variants use the same compiler. [All 288 samples](results/batch-for-windows-x64.csv) · [Earlier 0.1.7 data](results/batch-distance-windows-x64.csv).

    kerfettle build batch-distance/kernel.kft --object -o kernel.o
    kerfettle build batch-distance/checked.kft --object -o checked.o
    clang++ -O2 -ffp-contract=off -c batch-distance/reference.cpp -o reference.o
    clang++ -O2 batch-distance/host.cpp kernel.o checked.o reference.o -o batch-distance.exe
    ./batch-distance.exe > batch.csv
    python distance/report.py --compare batch.csv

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
