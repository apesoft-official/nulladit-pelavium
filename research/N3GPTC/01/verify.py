"""Reproduce deterministic evidence in a temporary directory, then discard it."""
# SPDX-License-Identifier: Apache-2.0
from fractions import Fraction
from pathlib import Path
import csv
import math
import subprocess
import sys
import tempfile
import check
import study as s

HERE = Path(__file__).resolve().parent


def run(script, *args):
    return subprocess.check_output([sys.executable, "-B", script, *args], cwd=HERE)


def hinge(model, f, t):
    hist = s.counts(model, f, False)
    return Fraction(sum(n*max(k-t, 0) for k, n in hist.items()), hist.total())


def shapes():
    assert len(s.TEAMS) == 56 and len(list(s.schedules("full"))) == 560
    assert all(len(s.NEXT[a]) == 10 for a in s.TEAMS)
    assert all(set(a).isdisjoint(b) and list(b) == sorted(b, reverse=True)
               for a, b in s.schedules("full"))
    for f in range(9):
        for t in range(7):
            a, b, c = [hinge(m, f, t) for m in ("full", "iid_pair", "repeat_pair")]
            assert a <= b <= c
            if not t:
                assert a == b == c == Fraction(6*(8-f),8)
        for q in (0, .25, .5, .75, 1):
            r = {m: s.integrate("grid", m, f=f, q=q) for m in s.MODES}
            for m, vals in r.items():
                assert math.isclose(vals["mi"]+vals["h_cond"], 3)
                assert math.isclose(vals["guess"], (1+7*vals["tv"])/8)
                assert 0 <= vals["mi"] <= 3 and 0 <= vals["tv"] <= 1
                if m != "direct" and q == 0:
                    assert vals["mi"] == 3
            assert r["full"]["mi"] == r["paired"]["mi"]
            assert r["full"]["mi"] <= r["static"]["mi"]+1e-12
        for m in ("full", "rotating"):
            slots = 6 if m == "full" else 3
            ideal = s.integrate("ideal", m, f=f, q=1)
            assert math.isclose(ideal["mi"], 3*math.comb(f,slots)/math.comb(8,slots), abs_tol=1e-12)
    assert s.integrate("a","full",intermediate=True)["mi"] == s.integrate("b","circle")["mi"]
    assert s.integrate("a","full",marker=.25)["mi"] > s.integrate("b","circle",marker=.25)["mi"]
    for r in s.repeated():
        if r["model"] == "rotating":
            p = math.comb(r["visible"],3)/56
            assert abs(r["reveal"] - (1-(1-p)**r["batches"])) < 1e-12


def read(name):
    with (HERE/"data"/(name+".csv")).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def reconciliate():
    sample, counts = read("sample"), read("paired_counts")
    assert len(sample) == 16*len(s.MODES)
    for r in sample:
        assert sorted(r["inputs"]) == sorted(r["outputs"]) == list("01234567")
        assert int(r["x"]) == r["inputs"].index("0")
        assert int(r["y"]) == r["outputs"].index("0")
    for r in read("contrasts"):
        rows = [c for c in counts if c["model"] == r["model"]]
        n = sum(int(c["n"]) for c in rows)
        assert n == int(r["n"]) == s.N
        assert sum(int(c["hit"])*int(c["n"]) for c in rows) == int(r["hits"])
        assert float(r["lo"]) <= float(r["exact_diff"]) <= float(r["hi"])


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run without -O")
    shapes()
    reconciliate()
    check.check(HERE/"data"/"results.csv")
    with tempfile.TemporaryDirectory() as folder:
        s.generate(Path(folder))
        actual = {p.name:p.read_bytes() for p in Path(folder).glob("*.csv")}
        expected = {p.name:p.read_bytes() for p in (HERE/"data").glob("*.csv")}
        assert actual == expected
    assert run("order.py") == (HERE/"order.csv").read_bytes()
    for args in (["--check","cost.csv"], ["--pilot","--check","cost_pilot.csv"]):
        print(run("cost.py",*args).decode().strip())
    if (HERE.parent/"verify_membership.py").is_file():
        run("../verify_membership.py")
    print("PASS: exact channel, convex ordering, matched simulations, repeated targets, local swaps and costs")
