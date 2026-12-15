"""Independent arithmetic check for the synthetic primary experiment.

For one tracked slot a uniform permutation acts like a uniform cyclic shift.
The known-pair sensitivity check applies to cyclic shifts alone.
No imports from the study. Run 'python3 check.py results.csv', substituting
the path to the exact-results table. With no argument, print reference values.
"""
import csv
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import permutations
from math import comb, isclose, log2
import sys


def convolve(a, b):
    # Ordinary sum of counts, used only for the number of hidden operations.
    out = Counter()
    for i, p in a.items():
        for j, q in b.items():
            out[i + j] += p * q
    return out


def hidden(draws):
    # Four of eight identities contribute unknown shifts.
    return {k: F(comb(4, k) * comb(4, draws - k), comb(8, draws))
            for k in range(draws + 1)}


def reference():
    one = hidden(3)
    schedules = dict(direct={0: F(1)}, static=one, circle=one, rotating=one,
                     repeat_pair={2*k: p for k, p in one.items()},
                     iid_pair=convolve(one, one), paired=hidden(6), full=hidden(6))
    # For a specified schedule, uniform X makes the posterior a reflection
    # and translation of the accumulated noise law. Compare inputs 0 and 1.
    p = [F(1)] + [F(0)] * 7
    step = [F(9, 16)] + [F(1, 16)] * 7
    metrics = []
    for k in range(7):
        h = -sum(v * log2(v) for v in p if v)
        tv = sum(abs(v - p[i-1]) for i, v in enumerate(p)) / 2
        metrics.append(dict(mi=3-h, tv=tv, guess=max(p), h_cond=h))
        p = [sum(step[j] * p[(i-j) % 8] for j in range(8)) for i in range(8)]
    return {model: {field: float(sum(w * metrics[k][field] for k, w in weights.items()))
                    for field in metrics[0]} for model, weights in schedules.items()}


def permutation_check():
    # Mapping m[r] gives the origin for recipient r. The full view reports
    # the shifted slot for every recipient. Use all 24 permutations and four
    # shifts, once with uniform noise and once with half identity/half uniform.
    for weights in ((1, 1, 1, 1), (5, 1, 1, 1)):
        target, full, anchored = (defaultdict(Counter) for _ in range(3))
        for m in permutations(range(4)):
            for shift, w in enumerate(weights):
                view = tuple((x + shift) % 4 for x in m)
                target[view[0]][m[0]] += w
                full[view][m[0]] += w
                if m[1] == 1:  # Publicly fixed non-target pairing
                    anchored[view][m] += w
        for view, a in full.items():
            b = target[view[0]]
            if any(a[x] * b.total() != b[x] * a.total() for x in range(4)):
                raise ValueError("Other labels changed the target posterior")
        if len(anchored) != 24 or any(len(c) != 1 for c in anchored.values()):
            raise ValueError("The fixed pair did not determine the full mapping")


def check(path):
    permutation_check()
    remaining = reference()
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["scenario"] != "primary":
                continue
            model = row["model"]
            if model not in remaining:
                raise ValueError(f"Unexpected or duplicated primary model {model}")
            for field, want in remaining.pop(model).items():
                if not isclose(float(row[field]), want, abs_tol=1e-8, rel_tol=0):
                    raise ValueError(f"{model} {field} expected {want}, found {row[field]}")
    if remaining:
        raise ValueError(f"Missing primary models {sorted(remaining)}")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        permutation_check()
        for name, vals in reference().items():
            print(name, vals)
    elif len(sys.argv) == 2:
        check(sys.argv[1])
        print("PASS: primary metrics and four-origin permutation checks")
    else:
        raise SystemExit("usage: python3 check.py [exact-results.csv]")
