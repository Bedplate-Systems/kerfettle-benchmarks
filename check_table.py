"""Verify the README's published measurements against the archived run."""
import json
from pathlib import Path
from statistics import median

from distance.report import ARCHIVE, FOR_ARCHIVE, table_rows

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

section = readme.split("## Squared distance", 1)[1].split("\n## ", 1)[0]
rows = [line for line in section.splitlines() if line.startswith("| ")][1:]
expected = list(table_rows(ARCHIVE))
if rows != expected:
    raise SystemExit("README distance rows differ from archived measurements")
print(f"Verified distance table and sample order across {len(expected)} footprints")

section = readme.split("## Batched squared differences", 1)[1].split("\n## ", 1)[0]
rows = [line for line in section.splitlines() if line.startswith("| ")][1:]
expected = list(table_rows(FOR_ARCHIVE, batch=True, compare=True))
if rows != expected:
    raise SystemExit("README batch rows differ from archived measurements")
print(f"Verified batch table and sample order across {len(expected)} footprints")
