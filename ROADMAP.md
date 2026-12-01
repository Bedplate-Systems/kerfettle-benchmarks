# Coverage

The arithmetic loop, compile latency and binary sizes are implemented for five compilers. Sequential array traversal now covers i32 sums and f64 squared distances. The f64 workload records elapsed time and effective read throughput across nine footprints from 4 KiB to 256 MiB. Add matrix and graph inputs with exact or explicitly bounded numerical error. The writable binary64 batch has a C++ comparison across eight footprints. SIMD follows a tested scalar version. Multithreading and GPU measurements require runtime and synchronization semantics first.
