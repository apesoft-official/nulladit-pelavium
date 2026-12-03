"""RESEARCH ONLY — synthetic negative control, no transport changes.

Original NULLADIT experiment. Independent seed groups for calibration and
held-out evaluation; matched seeds across the two experimental arms.
No production traces, message contents, or identities are recorded.
"""
from collections import Counter
from fractions import Fraction
import hashlib
import random
import unittest

import pelavium_v1 as pool
from test_cryptothermal_pool_cost import AggregateByteCost


def fixture(seed, direction, accounting=None):
    rng = random.Random(seed)
    auth = iter(range(1, 41))
    scheduler = pool.AccumulatedPoolScheduler(
        random_sources={"outbound": random.Random(seed + 1),
                        "inbound": random.Random(seed + 2)},
        random_bytes=rng.randbytes,
        authorization_bytes=lambda n: next(auth).to_bytes(n, "big"),
    )
    tokens = [i.to_bytes(pool.OPAQUE_ID_BYTES, "big") for i in range(1, 5)]
    for token in tokens:
        scheduler.enroll_registered_wallet(token, now=0)
    digest = hashlib.sha256()
    samples = []

    def record(cell):
        wire = cell.serialized()
        digest.update(wire)
        samples.append((len(wire), cell.synthetic))
        if accounting is not None:
            accounting.observe(cell)

    for i in range(120):
        record(scheduler.emit_real(direction, rng.choice(tokens),
                                  rng.randbytes(pool.CELL_BYTES), now=1))
    for _ in range(40):
        record(scheduler.allocate_cover(direction, now=2))
    assert scheduler.cover_share(direction) == .25
    rng.shuffle(samples)
    return digest.digest(), samples


def calibrate(samples):
    # Majority decision for each length, with a genuine-only default.
    counts = Counter(samples)
    return {length: counts[length, True] > counts[length, False]
            for length, _ in samples}


def evaluate(model, samples):
    correct = Counter()
    totals = Counter()
    for length, synthetic in samples:
        totals[synthetic] += 1
        correct[synthetic] += int(model.get(length, False) == synthetic)
    accuracy = Fraction(sum(correct.values()), len(samples))
    balanced = sum((Fraction(correct[label], totals[label])
                    for label in (True, False)), Fraction(0)) / 2
    return accuracy, balanced


def size_distance(samples):
    genuine = Counter(length for length, label in samples if not label)
    cover = Counter(length for length, label in samples if label)
    return sum((abs(Fraction(genuine[k], sum(genuine.values()))
                    - Fraction(cover[k], sum(cover.values())))
                for k in genuine.keys() | cover.keys()), Fraction(0)) / 2


class CryptothermalTraceControlTest(unittest.TestCase):
    def test_paired_trace_and_held_out_size_control(self):
        calibration, holdout = [], []
        for direction in pool.DIRECTIONS:
            for seed in range(16):
                baseline = fixture(seed, direction)
                accounting = AggregateByteCost()
                candidate = fixture(seed, direction, accounting)
                self.assertEqual(baseline, candidate)
                self.assertEqual(accounting.genuine_cells, 120)
                self.assertEqual(accounting.cover_cells, 40)
                self.assertEqual(accounting.bytes_per_genuine(), Fraction(16384, 3))
                (calibration if seed < 8 else holdout).extend(baseline[1])
        self.assertEqual(len(calibration), 2560)
        self.assertEqual(len(holdout), 2560)
        self.assertEqual(size_distance(holdout), 0)
        self.assertEqual(evaluate(calibrate(calibration), holdout),
                         (Fraction(3, 4), Fraction(1, 2)))
        print("paired synthetic traces 32/32 identical; calibration=2560 "
              "held_out=2560 TV=0 accuracy=0.75 balanced_accuracy=0.5",
              flush=True)

    def test_artificial_positive_control(self):
        # Deliberately unequal abstract lengths, NOT a proposed wire format.
        train = [(100, False)] * 3 + [(101, True)]
        held_out = [(100, False)] * 30 + [(101, True)] * 10
        self.assertEqual(size_distance(held_out), 1)
        self.assertEqual(evaluate(calibrate(train), held_out), (1, 1))
        print("artificial positive control TV=1 accuracy=1", flush=True)
