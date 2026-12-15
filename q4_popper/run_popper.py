#!/usr/bin/env python3
"""Question 4: learn classification rules with Popper, then test them.

For each class Popper sees only the 20 training integers. The learned rules are
then run on every other integer from 2 to 500.
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
from popper_tools import learn, prolog  # noqa: E402

CLASSES = ["prime", "prime_power", "semiprime", "sphenic", "square_free"]


def members(cls, background):
    """The integers that the learned rule puts in cls."""
    goal = f"forall(distinct(N, {cls}(N)), writeln(N))"
    return {int(n) for n in prolog(goal, background, HERE / "output/learned_rules.pl")}


def main():
    out = HERE / "output"
    out.mkdir(exist_ok=True)

    print("== Learning from the training integers ==")
    learned = {}
    for cls in CLASSES:
        learned[cls], log = learn(HERE / cls)
        print(f"\n--- {cls} ---\n{log.strip()}")
    (out / "learned_rules.pl").write_text(
        "% Learned by Popper from examples. Not written by hand.\n"
        + "".join("\n" + "\n".join(rules) + "\n" for rules in learned.values()))

    print("\n== Rules discovered ==")
    for rules in learned.values():
        print("\n".join(rules))

    with open(HERE / "unseen_expected.csv", newline="") as f:
        unseen = list(csv.DictReader(f))
    print(f"\n== Test on {len(unseen)} unseen integers ==")
    print(f"{'class':<13}{'TP':>5}{'TN':>5}{'FP':>5}{'FN':>5}{'accuracy':>10}")
    predicted, all_correct = {}, True
    for cls in CLASSES:
        predicted[cls] = members(cls, HERE / "unseen_bk.pl")
        numbers = {int(r["n"]) for r in unseen}
        actual = {int(r["n"]) for r in unseen if r[cls] == "yes"}
        tp, fp = len(predicted[cls] & actual), len(predicted[cls] - actual)
        fn = len(actual - predicted[cls])
        tn = len(numbers - predicted[cls] - actual)
        all_correct &= not (fp or fn)
        print(f"{cls:<13}{tp:>5}{tn:>5}{fp:>5}{fn:>5}{(tp + tn) / len(numbers):>10.1%}")

    print("\nSome of the unseen integers:")
    for n in (3, 4, 18, 64, 97, 100, 110, 143, 169, 330, 420, 499):
        if any(int(r["n"]) == n for r in unseen):
            found = [c for c in CLASSES if n in predicted[c]]
            print(f"  {n:<5}{', '.join(found) or 'none of the five classes'}")

    # The learned rules applied to the shared dataset, for compare_results.py
    rows = sorted((n, c) for c in CLASSES for n in members(c, HERE / c / "bk.pl"))
    with open(out / "results.csv", "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["n", "class"])
        writer.writerows(rows)
    return 0 if all_correct else 1


if __name__ == "__main__":
    sys.exit(main())
