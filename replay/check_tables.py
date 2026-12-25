"""Check the published Savanty results snapshot. Standard library only."""

import csv
import hashlib
import json
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "results"
SYSTEMS = (
    "B1_llm_direct",
    "B2_llm_cot",
    "B3_savanty_norepair",
    "B4_logiclm_style",
    "B5_savanty_typed_core",
)


def inventory():
    rows = [json.loads(line) for line in (RESULTS / "rows.jsonl").read_bytes().splitlines()]
    specs = {
        p.stem: json.loads(p.read_bytes())
        for p in (HERE.parent / "benchmark/problems").glob("*.json")
    }
    seen = set()
    pairs = {}
    for r in rows:
        problem, model, system = r["problem_id"], r["model"], r["system"]
        key = (problem, model, system)
        if key in seen or system not in SYSTEMS:
            raise ValueError(f"Unexpected or duplicate record: {key}")
        seen.add(key)
        spec = specs[problem]
        if (
            spec["id"],
            spec["domain"],
            spec["size"],
            spec["variant"],
            spec["feasible"],
            spec["optimal_value"],
        ) != (problem, r["domain"], r["size"], r["variant"], r["gt_feasible"], r["gt_optimal"]):
            raise ValueError(f"Problem metadata differs: {key}")
        pairs.setdefault((problem, model), {})[system] = r["feasible_correct"]
    print(
        "Unique records, distinct problem IDs, errors:",
        len(seen),
        len({p for p, _, _ in seen}),
        sum(r["reported"] == "error" for r in rows),
    )
    print("System counts by model (B1 through B5)")
    for model in sorted({m for _, m, _ in seen}):
        print(model, *[sum(m == model and s == system for _, m, s in seen) for system in SYSTEMS])
    coverage = Counter(p for p, _, _ in seen)
    groups = {(m, s) for _, m, s in seen}
    print("Problems covered in every group:", sum(n == len(groups) for n in coverage.values()))
    b4, b5 = SYSTEMS[-2:]
    choices = Counter((v[b5], v[b4]) for v in pairs.values() if b4 in v and b5 in v)
    print(
        "B5 only, B4 only, both, neither:",
        choices[True, False],
        choices[False, True],
        choices[True, True],
        choices[False, False],
    )
    return Counter((m, s) for _, m, s in seen)


def counts(folder):
    with (folder / "metrics.csv").open(newline="") as f:
        return {(r["model"], r["system"]): int(r["n"]) for r in csv.DictReader(f)}


def main():
    data = {}
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        raw = (RESULTS / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError(f"Snapshot mismatch: {name}. Check revision and LF/CRLF handling.")
        data[name] = raw
    expected = inventory()
    stored = counts(RESULTS)
    print("Archived CSV total:", sum(stored.values()))
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / "results"
        folder.mkdir()
        for name in ("tables.py", "rows.jsonl"):
            (folder / name).write_bytes(data[name])
        subprocess.run(
            [sys.executable, "-I", "-B", "results/tables.py"],
            cwd=tmp,
            check=True,
            stdout=subprocess.DEVNULL,
        )
        generated = counts(folder)
        if generated != expected:
            raise ValueError("Generated CSV counts differ from raw records")
        print("Regenerated CSV total:", sum(generated.values()))
        print(
            "Groups with different n:",
            sum(stored.get(k) != generated.get(k) for k in stored.keys() | generated.keys()),
        )
        for name in ("metrics.csv", "summary.txt", "tables.tex", "tables_variant.tex"):
            print(name, "identical" if data[name] == (folder / name).read_bytes() else "different")
        for parent, title in ((RESULTS, "Archived"), (folder, "Regenerated")):
            print("\n" + title)
            print((parent / "summary.txt").read_text().strip())


if __name__ == "__main__":
    main()
