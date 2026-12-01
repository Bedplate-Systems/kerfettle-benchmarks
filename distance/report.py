import argparse
import csv
from math import isfinite
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "results/distance-sizes-windows-x64.csv"
BATCH_ARCHIVE = ROOT / "results/batch-distance-windows-x64.csv"
FOR_ARCHIVE = ROOT / "results/batch-for-windows-x64.csv"
KERNELS = ("Kerfettle", "C++")
ELEMENTS_PER_SAMPLE = 1 << 25
PAIRS = 10


def table_rows(path, *, batch=False, compare=False):
    kernels = ("Kerfettle for", "Kerfettle while", "C++") if compare else KERNELS
    orders = ((0, 1, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0), (1, 0, 2), (0, 2, 1)) * 2 if compare else (
        (0, 1), (1, 0)
    ) * (PAIRS // 2)
    footprint_bytes = 24 if batch else 16
    max_exponent = 22 if batch else 24
    elements_per_sample = ELEMENTS_PER_SAMPLE // 2 if batch else ELEMENTS_PER_SAMPLE
    with path.open(newline="") as stream:
        samples = iter(csv.DictReader(stream))
        for exponent in range(8, max_exponent + 1, 2):
            elements = 1 << exponent
            calls = elements_per_sample // elements
            times = {kernel: [] for kernel in kernels}
            for pair, order in enumerate(orders):
                for position, variant in enumerate(order):
                    kernel = kernels[variant]
                    sample = next(samples, None)
                    expected = (str(elements), str(calls), str(pair + 1), str(position + 1), kernel)
                    if sample is None or tuple(sample[key] for key in
                            ("elements", "calls", "pair", "position", "kernel")) != expected:
                        raise ValueError(f"{path}: invalid sample at {expected}")
                    ms = float(sample["milliseconds"])
                    if not isfinite(ms) or ms <= 0:
                        raise ValueError(f"{path}: invalid duration at {expected}")
                    times[kernel].append(ms)
            size = elements * footprint_bytes
            footprint = f"{size / (1 << 20):g} MiB" if size >= 1 << 20 else f"{size >> 10} KiB"
            cells = []
            for kernel in kernels:
                ms = times[kernel]
                cells.append(f"{median(ms):.3f} ({min(ms):.3f}–{max(ms):.3f})")
            if compare:
                cells.append(f"{median(times['Kerfettle while']) / median(times['Kerfettle for']):.2f}×")
            else:
                for kernel in kernels:
                    cells.append(f"{size * calls / (median(times[kernel]) * 1e6):.2f}")
            yield f"| {footprint} | {calls:,} | {' | '.join(cells)} |"
        if next(samples, None) is not None:
            raise ValueError(f"{path}: unexpected extra samples")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Validate distance samples and render the Markdown table rows")
    parser.add_argument("csv", type=Path, nargs="?")
    parser.add_argument("--batch", action="store_true")
    parser.add_argument("--compare", action="store_true")
    args = parser.parse_args()
    archive = FOR_ARCHIVE if args.compare else BATCH_ARCHIVE if args.batch else ARCHIVE
    for row in table_rows(args.csv or archive, batch=args.batch or args.compare, compare=args.compare):
        print(row)
