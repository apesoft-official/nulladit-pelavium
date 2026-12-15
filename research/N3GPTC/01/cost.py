"""Offline workload and availability models. No sockets, ledger or rewards."""
# SPDX-License-Identifier: Apache-2.0
import argparse
import csv
from itertools import combinations
from math import sqrt
from random import Random
from statistics import median
import sys
from time import process_time_ns

MODES = ("direct", "static", "circle", "rotating", "repeat_pair", "iid_pair", "paired", "full")
DISJOINT = ("paired", "full")
TWO = ("repeat_pair", "iid_pair", *DISJOINT)
TEAMS = tuple(combinations(range(8), 3))
NEXT = {a: tuple(b for b in TEAMS if set(a).isdisjoint(b)) for a in TEAMS}
BATCHES, WIDTHS, SIZE, REPS, TRIALS = 128, (8, 64, 512), 256, 9, 20000
TIME_FIELDS = [f"cpu_ns_{r+1}" for r in range(REPS)]


def schedule(mode):
    # Separate streams couple the initial triple and the indices of later draws.
    start, later = Random(412), Random(413)
    team = start.choice(TEAMS)
    for p in range(BATCHES + (mode in TWO)):
        if p and mode in DISJOINT:
            team = later.choice(NEXT[team])
        elif p and mode in ("rotating", "iid_pair"):
            team = later.choice(TEAMS)
        if mode == "direct":
            yield ()
        else:
            yield team[::-1] if mode == "full" and p % 2 else team


def workload(width):
    batches = []
    for b in range(BATCHES):
        frames, labels = [], [0] * 4
        for j in range(width):
            origin = (b + j // 8) % 8
            dest = (origin + j) % 8
            cover = (j + b // 2) % 4 == 3
            labels[cover] += 1
            if origin == dest:
                labels[2 + cover] += 1
            # Only a synthetic serial and padding enter the copy loop.
            frames.append((b * width + j).to_bytes(SIZE, "big"))
        assert labels[:2] == [3 * width // 4, width // 4]
        batches.append((frames, labels))
    return batches


def run(mode, batches):
    two = mode in TWO
    pending, copies, delivered = None, 0, [0] * 4
    for p, team in enumerate(schedule(mode)):
        # Complete the preceding batch first, then admit a fresh one.
        for b in range(max(0, p - two), min(BATCHES, p + 1)):
            frames, labels = batches[b]
            if b == p:
                tags = () if mode == "direct" else (8 if mode == "static" else 9,)
            else:
                frames, tags = pending, ()
                pending = None
            final = p == b + two
            for tag in tags + team + ((10,) if final else ()):
                marker = bytes([tag])
                frames = [marker + f[1:] for f in frames]
                copies += len(frames)
            if final:
                delivered = [x + y for x, y in zip(delivered, labels)]
            else:
                pending = frames
    assert pending is None
    return copies * SIZE, *delivered


def interval(hits):
    z, n, p = 1.959963984540054, TRIALS, hits / TRIALS
    mid, den = p + z*z/(2*n), 1 + z*z/n
    h = z * sqrt(p*(1-p)/n + z*z/(4*n*n))
    return round(max(0, (mid-h)/den), 7), round(min(1, (mid+h)/den), 7)


def reliability():
    # Each trial restarts from a new uniform first triple. Both disruptions
    # are imposed separately on the same schedules, never simultaneously.
    rng = Random(414)
    count = {mode: [0, 0] for mode in MODES}
    for _ in range(TRIALS):
        a = rng.choice(TEAMS)
        iid, disjoint = rng.choice(TEAMS), rng.choice(NEXT[a])
        up = [{i for i in range(8) if rng.randrange(100)} for _ in range(2)]
        for mode in MODES:
            first = () if mode == "direct" else a
            second = disjoint if mode in DISJOINT else iid if mode == "iid_pair" else ()
            if mode == "repeat_pair":
                second = first
            count[mode][0] += up[0].issuperset(first) and up[1].issuperset(second)
            count[mode][1] += 0 not in first + second
    result = {}
    for mode, hits in count.items():
        slots = 0 if mode == "direct" else 6 if mode in TWO else 3
        fixed = (1. if mode == "direct" else 1/4 if mode in DISJOINT
                 else (5/8)**2 if mode == "iid_pair" else 5/8)
        row = {"trials": TRIALS}
        for key, k, exact in zip(("transient", "fixed"), hits, (.99**slots, fixed)):
            lo, hi = interval(k)
            row.update({key+"_hits": k, key+"_lo": lo, key+"_hi": hi,
                        key+"_exact": round(exact, 12)})
        result[mode] = row
    return result


def experiment(check):
    assert len(set(schedule("repeat_pair"))) == 1
    for mode in DISJOINT:
        ts = list(schedule(mode))
        assert all(set(a).isdisjoint(b) for a, b in zip(ts, ts[1:]))
        assert all(t == tuple(sorted(t, reverse=mode == "full" and p % 2))
                   for p, t in enumerate(ts))
    rel = reliability()
    rows = []
    for w in WIDTHS:
        batches, cells = workload(w), w * BATCHES
        times = {m: [] for m in MODES}
        expected = {}
        for m in MODES:
            copies = 1 if m == "direct" else 8 if m in TWO else 5
            expected[m] = (copies*SIZE*cells, 3*cells//4, cells//4,
                           3*cells//32, cells//32)
            assert run(m, batches) == expected[m]  # warmup and verification
        if not check:
            rng = Random(415 + w)
            for _ in range(REPS):
                for m in rng.sample(MODES, len(MODES)):
                    start = process_time_ns()
                    observed = run(m, batches)
                    times[m].append(process_time_ns() - start)
                    assert observed == expected[m]
        for m in MODES:
            if check:
                times[m] = [int(check[len(rows)][f]) for f in TIME_FIELDS]
            assert min(times[m]) > 0
            nbytes, ordinary, cover, so, sc = expected[m]
            rows.append(dict(mode=m, width=w, batches=BATCHES,
                             positions=BATCHES + (m in TWO), ordinary=ordinary,
                             cover=cover, self_ordinary=so, self_cover=sc, rewards=0,
                             total_bytes=nbytes, bytes_per_cell=nbytes//cells,
                             **rel[m], **dict(zip(TIME_FIELDS, times[m])),
                             median_us_cell=round(median(times[m]) / cells / 1000, 6)))
    return rows


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Disable Python optimization to run the checks.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", type=argparse.FileType("r"))
    parser.add_argument("--pilot", action="store_true",
                        help="use the earlier seven-model benchmark order")
    args = parser.parse_args()
    if args.pilot:
        MODES = tuple(m for m in MODES if m != "repeat_pair")
    if args.check:
        saved = list(csv.DictReader(args.check))
        assert len(saved) == len(MODES) * len(WIDTHS)
        for a, b in zip(saved, experiment(saved)):
            assert a == {k: str(v) for k, v in b.items()}, (a["mode"], a["width"])
        print(f"{len(saved)} rows verified. Timings checked for consistency only.")
    else:
        data = experiment(None)
        writer = csv.DictWriter(sys.stdout, fieldnames=data[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)
