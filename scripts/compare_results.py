#!/usr/bin/env python3
"""Check the results of Questions 1-4 against each other and the answer key."""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLASSES = ["prime", "prime_power", "semiprime", "sphenic", "square_free"]
SYSTEMS = {"Prolog": "q1_prolog", "Datalog": "q2_datalog",
           "Neo4j": "q3_neo4j", "Popper": "q4_popper"}


def read(path):
    with open(ROOT / path, newline="") as f:
        return list(csv.DictReader(f))


def main():
    key = read("data/expected.csv")
    expected = {(int(r["n"]), c) for r in key for c in CLASSES if r[c] == "yes"}
    results = {name: {(int(r["n"]), r["class"]) for r in read(f"{d}/output/results.csv")}
               for name, d in SYSTEMS.items()}

    lines = ["# Comparison of the four implementations", "",
             "| n | Factorisation | Classes | More than one class | "
             + " | ".join(SYSTEMS) + " |",
             "|---|---|---|---|" + "---|" * len(SYSTEMS)]
    for row in key:
        n = int(row["n"])
        classes = [c for c in CLASSES if (n, c) in expected]
        marks = ["correct" if {c for m, c in found if m == n} == set(classes) else "WRONG"
                 for found in results.values()]
        lines.append(f"| {n} | {row['factorisation']} | {', '.join(classes) or 'none'} | "
                     f"{'**yes**' if len(classes) > 1 else 'no'} | {' | '.join(marks)} |")
    lines.append("")
    ok = True
    for name, found in results.items():
        wrong = len(found ^ expected)
        ok &= not wrong
        lines.append(f"- {name}: {len(key) * len(CLASSES) - wrong} of "
                     f"{len(key) * len(CLASSES)} decisions match the answer key")
    text = "\n".join(lines) + "\n"
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results/comparison.md").write_text(text)
    print(text)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
