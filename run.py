"""Run from this repository. Emit one JSON report after successful validation."""
import argparse
import json
import os
from pathlib import Path
import platform
import subprocess
import tempfile
import time

def oracle(seed, steps):
    # Exponentiate the affine transform, independently of the kernel's linear loop.
    a, b = 1664525, 1013904223
    mask = (1 << 32) - 1
    while steps:
        if steps & 1:
            seed = (a * seed + b) & mask
        b, a = ((a + 1) * b) & mask, a * a & mask
        steps //= 2
    return seed

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--kerfettle", required=True, type=Path)
    args = parser.parse_args()
    kerfettle = str(args.kerfettle.resolve(strict=True))
    clang = os.environ.get("KERFETTLE_CLANG", "clang")
    commands = {
        "Kerfettle": [kerfettle, "build", "kernels/mix.kft", "--object", "-o"],
        "C": [clang, "-O2", "-c", "kernels/mix.c", "-o"],
        "C++": [clang, "-O2", "-c", "kernels/mix.cpp", "-o"],
        "Rust": ["rustc", "--crate-type=lib", "--emit=obj", "-Copt-level=2", "-Cpanic=abort", "kernels/mix.rs", "-o"],
        "Zig": ["zig", "build-obj", "-mcpu", "baseline", "-O", "ReleaseFast", "kernels/mix.zig"],
    }
    data = {"system": platform.platform(), "arch": platform.machine(), "cpu": platform.processor(),
            "logical_cpus": os.cpu_count(), "versions": {}, "runs": {}}
    with tempfile.TemporaryDirectory() as work:
        for name, cmd in commands.items():
            version = [cmd[0], "version" if name == "Zig" else "--version"]
            data["versions"][name] = subprocess.check_output(version, text=True).strip()
            obj = Path(work) / (name + ".o")
            exe = Path(work) / (name + (".exe" if os.name == "nt" else ".out"))
            build = cmd + ([f"-femit-bin={obj}"] if name == "Zig" else [str(obj)])
            start = time.perf_counter()
            subprocess.run(build, check=True)
            compile_seconds = time.perf_counter() - start
            link = [clang, "-O2", "host.c", str(obj), "-o", str(exe)]
            subprocess.run(link, check=True)
            def sample(seed, count, repeats):
                line = subprocess.check_output([exe, str(seed), str(count), str(repeats)], text=True)
                result, seconds = line.split()
                if int(result) != oracle(seed, count * repeats):
                    raise ValueError(f"{name} returned {result} for {seed}, {count}, {repeats}")
                return float(seconds)
            for seed in [0, 1, 0x7fffffff, 0xffffffff]:
                for count in [0, 1, 2, 31, 1000]:
                    sample(seed, count, 1)
            inputs = [17, 100003, 20000]
            samples = [sample(*inputs) for _ in range(5)]
            data["runs"][name] = dict(build=build, link=link, inputs=inputs, seconds=samples,
                                      compile_seconds=compile_seconds, object_bytes=obj.stat().st_size,
                                      executable_bytes=exe.stat().st_size)
    args.out.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
