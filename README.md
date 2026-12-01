# Kerfettle benchmarks

The first workload is an integer recurrence modulo 2^32. Each compiler builds a kernel object. The same C harness links to each object, supplies runtime inputs and times the loop. A Python affine-transform reference validates boundary cases before sampling and checks every timed result.

## Squared distance of coordinate buffers · Windows x64

One CPU thread computes half the sum of squared coordinate differences over two contiguous arrays of 1,048,576 doubles (16 MiB total). Both kernels borrow the same buffers and accumulate in input order. Each timed sample covers 32 calls. Ten pairs alternate which implementation runs first, after one warm-up call each.

| Kernel | Median, ms | Minimum, ms | Maximum, ms |
|---|---:|---:|---:|
| Kerfettle | 27.850 | 26.783 | 32.579 |
| C++ | 28.657 | 26.888 | 31.701 |

The ranges overlap. These measurements cover repeated calls on this host. Allocation and input generation occur before timing. The harness checks every return value against an independent integer sum. Coordinates are multiples of 1/8, and every intermediate sum for this dataset is exactly representable in binary64.

Windows x64 build 26300, AMD64 Family 25 Model 80 Stepping 0, 12 logical CPUs. Kerfettle 0.1.6 (12be367) and Clang++ 20.1.8 target x86_64-pc-windows-msvc at O2, without fast math or link-time optimization. [All 20 samples in execution order](results/distance-windows-x64.csv) · [Kerfettle kernel](distance/kernel.kft) · [C++ kernel](distance/reference.cpp).

To reproduce with these compilers on PATH, run from the repository root in an x64 developer shell:

    kerfettle build distance/kernel.kft --object -o kernel.o
    clang++ -O2 -ffp-contract=off -c distance/reference.cpp -o reference.o
    clang++ -O2 distance/host.cpp kernel.o reference.o -o distance-bench.exe
    ./distance-bench.exe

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
