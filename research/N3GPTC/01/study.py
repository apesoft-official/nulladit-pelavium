"""Finite synthetic channels, matched permutations and repeated targets. No I/O except CSV."""
# SPDX-License-Identifier: Apache-2.0
from collections import Counter
from functools import cache
from itertools import combinations, product
from math import fsum, log, log2, sqrt
from pathlib import Path
from random import Random
import csv
import sys

R = tuple(range(8))
TEAMS = tuple(combinations(R, 3))
NEXT = {a: tuple(b for b in TEAMS if set(a).isdisjoint(b)) for a in TEAMS}
SINGLE = ("static", "circle", "rotating")
MODES = ("direct", *SINGLE, "repeat_pair", "iid_pair", "paired", "full")
N, SEED = 32768, 331560


def schedules(model):
    if model == "direct":
        yield ()
        return
    for a in TEAMS:
        if model in SINGLE:
            yield (a,)
        else:
            choices = (a,) if model == "repeat_pair" else TEAMS if model == "iid_pair" else NEXT[a]
            for b in choices:
                yield a, b[::-1] if model == "full" else b


@cache
def counts(model, f, intermediate):
    # The entire permutation at stage one screens off subsequent observations.
    return Counter(sum(i >= f for t in (s[:1] if intermediate else s) for i in t)
                   for s in schedules(model))


def entropy(ps):
    return -fsum(p * log2(p) for p in ps if p)


@cache
def one(k, q, skew):
    prior = [0.5] + [0.5/7]*7 if skew else [1/8]*8
    a = (1-q)**k
    # W[x][y] = Pr(final slot y of target | X=x, schedule)
    W = [[a*(x == y) + (1-a)/8 for y in R] for x in R]
    joint = [[prior[x]*W[x][y] for x in R] for y in R]
    py = list(map(fsum, joint))
    resid = fsum(p*entropy(v/p for v in col) for p, col in zip(py, joint) if p)
    guess = fsum(map(max, joint))
    tv = fsum(abs(u-v) for u, v in zip(W[0], W[1]))/2
    return entropy(prior), resid, guess, tv


def integrate(scenario, model, f=4, q=.5, skew=False, intermediate=False, marker=0):
    hist = counts(model, f, intermediate)
    total = hist.total()
    s = len(next(schedules(model)))
    h, rem, guess, tv = [fsum(w*one(k, q, skew)[j] for k, w in hist.items())/total
                         for j in range(4)]
    no_flag = (1-marker)**s
    return dict(scenario=scenario, model=model, f=f, q=q, skew=int(skew),
                intermediate=int(intermediate), marker=marker, schedules=total,
                h_prior=h, h_cond=no_flag*rem, mi=h-no_flag*rem,
                tv=1-no_flag*(1-tv), guess=1-no_flag*(1-guess))


def exact():
    for m in MODES:
        yield integrate("primary", m)
        for f, q in product(range(9), (0, .25, .5, .75, 1)):
            yield integrate("grid", m, f=f, q=q)
        yield integrate("skew", m, skew=True)
        yield integrate("intermediate", m, intermediate=True)
        for p in (0, .1, .25, .5, 1):
            yield integrate("flag", m, marker=p)


def execute(assignment, sched, shuffle):
    # Each position initially corresponds to an origin. Its value is a recipient.
    cells, k = assignment, 0
    for j, team in enumerate(sched):
        for i in team:
            if i >= 4:
                k += 1
                cells = tuple(cells[z] for z in shuffle[j][i])
    return k, cells.index(0), cells


def density(k, correct):
    return log2(1 + (7 if correct else -1)*(.5**k))


def simulate():
    rng = Random(SEED)
    hist, examples = Counter(), []
    for t in range(N):
        xmap = tuple(rng.sample(R, 8))
        x = xmap.index(0)
        a = rng.choice(TEAMS)
        b, c = rng.choice(TEAMS), rng.choice(NEXT[a])
        # Pair random tapes by operator and stage across arms, never across episodes.
        tape = [{i: (tuple(rng.sample(R, 8)) if rng.randrange(2) else R)
                 for i in range(4, 8)} for _ in range(2)]
        ss = [(), (a,), (a,), (a,), (a, a), (a, b), (a, c), (a, c[::-1])]
        draws = [execute(xmap, s, tape) for s in ss]
        kf, yf, _ = draws[-1]
        for m, s, (k, y, cells) in zip(MODES, ss, draws):
            hist[m, k, int(x == y), kf, int(x == yf)] += 1
            if t < 16:
                encode = lambda v: ''.join(map(str, v))
                examples.append(dict(episode=t, model=m, inputs=encode(xmap),
                                     stage1=encode(s[0]) if s else "",
                                     stage2=encode(s[1]) if len(s)>1 else "",
                                     outputs=encode(cells), x=x, y=y, hidden=k))
    rows, contrast = [], []
    # Bounds hold for primary q=1/2: density in [-1,3], paired difference in [-4,4].
    radius = 8*sqrt(log(2*7/.05)/(2*N))
    for m in MODES:
        terms, delta, hits = [], [], 0
        for (mode, k, hit, kf, hf), n in sorted(hist.items()):
            if mode != m:
                continue
            rows.append(dict(model=m, hidden=k, hit=hit, full_hidden=kf, full_hit=hf, n=n))
            terms.append(n*density(k, hit))
            delta.append(n*(density(k, hit)-density(kf, hf)))
            hits += n*hit
        est = fsum(delta)/N
        truth = integrate("primary", m)["mi"] - integrate("primary", "full")["mi"]
        half = radius if m != "full" else 0
        contrast.append(dict(model=m, n=N, hits=hits, mc_mi=fsum(terms)/N,
                             exact_diff=truth, mc_diff=est, lo=est-half, hi=est+half))
    return rows, examples, contrast


def repeated():
    # Ideal mixing only. Same target across B batches. Unrelated labels are redrawn.
    # At q=1, visible-only schedules reveal X. Any hidden shuffle erases it.
    for f in (4, 6, 7):
        for m in MODES:
            # States hold unnormalised survivor mass. Fresh triples are sampled
            # at pulse times. Consecutive two-stage batches share their middle team.
            state = {a: 1/56 for a in TEAMS}
            for t in range(1, 17):
                new = Counter()
                for a, mass in state.items():
                    nxt = NEXT[a] if m in ("paired", "full") else (
                        TEAMS if m in ("rotating", "iid_pair") else (a,))
                    for b in nxt:
                        exposed = m == "direct" or (max(a)<f and (m in SINGLE or max(b)<f))
                        if not exposed:
                            new[b] += mass/len(nxt)
                state = new
                if t in (1, 2, 3, 4, 8, 12, 13, 16):
                    p = max(0., 1-fsum(state.values()))
                    yield dict(model=m, visible=f, batches=t, reveal=p, mi=3*p)


def generate(folder):
    folder.mkdir(exist_ok=True, parents=True)
    hist, sample, contrast = simulate()
    for fn, rows in [("results", list(exact())), ("paired_counts", hist),
                     ("sample", sample), ("contrasts", contrast), ("repeated", list(repeated()))]:
        with (folder/(fn+".csv")).open("x", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, rows[0], lineterminator="\n")
            writer.writeheader()
            for row in rows:
                writer.writerow({k: (round(v, 12) if isinstance(v, float) else v)
                                 for k,v in row.items()})


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 study.py NEW_DIRECTORY")
    generate(Path(sys.argv[1]))
