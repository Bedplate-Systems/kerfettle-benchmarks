import argparse
import csv
from math import isfinite
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "results/distance-sizes-windows-x64.csv"
KERNELS = ("Kerfettle", "C++")
ELEMENTS_PER_SAMPLE = 1 << 25
PAIRS = 10


def table_rows(path):
    with path.open(newline="") as stream:
        samples = iter(csv.DictReader(stream))
        for exponent in range(8, 25, 2):
            elements = 1 << exponent
            calls = ELEMENTS_PER_SAMPLE // elements
            times = {kernel: [] for kernel in KERNELS}
            for pair in range(PAIRS):
                for position in range(2):
                    kernel = KERNELS[(pair + position) % 2]
                    sample = next(samples, None)
                    expected = (str(elements), str(calls), str(pair + 1), str(position + 1), kernel)
                    if sample is None or tuple(sample[key] for key in
                            ("elements", "calls", "pair", "position", "kernel")) != expected:
                        raise ValueError(f"{path}: invalid sample at {expected}")
                    ms = float(sample["milliseconds"])
                    if not isfinite(ms) or ms <= 0:
                        raise ValueError(f"{path}: invalid duration at {expected}")
                    times[kernel].append(ms)
            size = elements * 16
            footprint = f"{size >> 20} MiB" if size >= 1 << 20 else f"{size >> 10} KiB"
            cells = []
            for kernel in KERNELS:
                ms = times[kernel]
                cells.append(f"{median(ms):.3f} ({min(ms):.3f}–{max(ms):.3f})")
            for kernel in KERNELS:
                cells.append(f"{size * calls / (median(times[kernel]) * 1e6):.2f}")
            yield f"| {footprint} | {calls:,} | {' | '.join(cells)} |"
        if next(samples, None) is not None:
            raise ValueError(f"{path}: unexpected extra samples")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Validate distance samples and render the Markdown table rows")
    parser.add_argument("csv", type=Path, nargs="?", default=ARCHIVE)
    for row in table_rows(parser.parse_args().csv):
        print(row)
