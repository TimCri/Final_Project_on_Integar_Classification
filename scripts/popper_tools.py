"""Run Popper on a task folder and return the rules it learns (Questions 4 and 5)."""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POPPER = ROOT / "tools/Popper/popper.py"


def learn(task_dir):
    """Return (rules, log) for a folder holding bk.pl, exs.pl and bias.pl."""
    if not POPPER.exists():
        raise SystemExit("Popper is not installed. Run: make setup")
    run = subprocess.run([sys.executable, "-u", "-W", "ignore", str(POPPER), str(task_dir)],
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=600)
    log = run.stdout
    solution = log.partition(" SOLUTION ")[2]
    rules = [l.strip() for l in solution.splitlines() if ":-" in l]
    if run.returncode or not rules:
        raise SystemExit(f"Popper found no rules for {task_dir}:\n{log}")
    # Popper names variables V0, V1, ...; A, B, ... is easier to read.
    rules = [re.sub(r"\bV(\d+)\b", lambda m: chr(65 + int(m.group(1))), r) for r in rules]
    return [r.replace(":- ", " :- ").replace("),", "), ") for r in rules], log


def prolog(goal, *files):
    """Load files in SWI-Prolog, run goal and return the lines it prints."""
    run = subprocess.run(["swipl", "-q", "-g", goal, "-t", "halt", *map(str, files)],
                         capture_output=True, text=True, timeout=120)
    if run.returncode or run.stderr.strip():
        raise SystemExit(f"Prolog error:\n{run.stderr}")
    return run.stdout.splitlines()
