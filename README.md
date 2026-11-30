# Swarf benchmarks

The first workload is an integer recurrence modulo 2^32. Each compiler builds a kernel object. The same C harness links to each object, supplies runtime inputs and times the loop. A Python affine-transform reference validates boundary cases before sampling and checks every timed result.

Use a host x64 developer shell with Clang, Rust, Zig 0.14.1 and Python on PATH. Set SWARF_CLANG if necessary. Build Swarf with cargo build --release --locked at revision 2f287d9f3e29d8044c5b1dfd8af8d6f3f3d964ac. From this directory run:

    python run.py --swarf /absolute/path/to/swarf --out raw.json

The JSON contains each build/link command, runtime arguments (seed, steps per call, repeats), raw clock samples, compiler wall time, object and executable bytes, versions and host information. Temporary object paths change between runs. On Windows the C runtime clock measures elapsed time. On Unix it measures process CPU time. Compare within one host. Zig ReleaseFast and the other compilers' O2 settings are recorded separately. Optimizers may simplify the recurrence. These samples cannot establish a general language speed ranking.
