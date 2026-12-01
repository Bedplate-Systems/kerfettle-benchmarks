"""Verify the README's published measurements against the archived run."""
import csv
import json
from pathlib import Path
from statistics import median

root = Path(__file__).resolve().parent
report = json.loads((root / "results/windows-x64.json").read_text(encoding="utf-8"))
readme = (root / "README.md").read_text(encoding="utf-8")
section = readme.split("## Arithmetic benchmark", 1)[1].split("\n## ", 1)[0]
rows = [line for line in section.splitlines() if line.startswith("| ")][1:]
expected = []
for compiler, run in report["runs"].items():
    samples = [seconds * 1000 for seconds in run["seconds"]]
    expected.append(
        f"| {compiler} | {median(samples):.0f} | {min(samples):.0f}–{max(samples):.0f} | "
        f"{run['compile_seconds'] * 1000:.1f} | {run['object_bytes']:,} | "
        f"{run['executable_bytes']:,} |"
    )
if rows != expected:
    raise SystemExit("README benchmark rows differ from results/windows-x64.json")
print(f"Verified {len(expected)} README rows")

# Check the archived sample order as well as the displayed summaries.
with (root / "results/distance-windows-x64.csv").open(newline="") as stream:
    samples = list(csv.DictReader(stream))
if len(samples) != 20:
    raise SystemExit("Expected ten pairs of distance measurements")
times = {"Kerfettle": [], "C++": []}
for i, sample in enumerate(samples):
    pair, position = divmod(i, 2)
    name = ("Kerfettle", "C++")[(pair + position) % 2]
    if (sample["pair"], sample["position"], sample["kernel"]) != (str(pair + 1), str(position + 1), name):
        raise SystemExit("Invalid distance sample order")
    times[name].append(float(sample["milliseconds"]))
section = readme.split("## Squared distance", 1)[1].split("\n## ", 1)[0]
rows = [line for line in section.splitlines() if line.startswith("| ")][1:]
expected = [f"| {name} | {median(v):.3f} | {min(v):.3f} | {max(v):.3f} |" for name, v in times.items()]
if rows != expected:
    raise SystemExit("README distance rows differ from archived measurements")
print("Verified both distance rows and all 20 samples")
