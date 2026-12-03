"""RESEARCH ONLY — NOT DEPLOYED. Synthetic application-cell evidence.

Original NULLADIT test; no crypto, transport, user data or external libraries.
NODSEL: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
Python Software Foundation, collections — Container datatypes, Python 3.12
documentation (2023 series), https://docs.python.org/3.12/library/collections.html#collections.Counter
documents the histogram tally; the experiment and classifier are original.
"""
from collections import Counter
from fractions import Fraction
import random
import unittest

from pelavium_v1 import AccumulatedPoolScheduler, CELL_BYTES, DIRECTIONS


def sample(seed):
    rng = random.Random(seed)
    scheduler = AccumulatedPoolScheduler(
        random_sources={d: random.Random(seed + i + 1) for i, d in enumerate(DIRECTIONS)},
        random_bytes=rng.randbytes,
        authorization_bytes=rng.randbytes,
    )
    tokens = [i.to_bytes(32, "big") for i in range(1, 9)]
    for token in tokens:
        scheduler.enroll_registered_wallet(token, now=0)
    rows = []
    for direction in DIRECTIONS:
        for group in range(32):
            for _ in range(3):
                # Already opaque, fixed-size fixture, NOT an encrypted message.
                cell = scheduler.emit_real(direction, rng.choice(tokens),
                                           rng.randbytes(CELL_BYTES), now=group)
                rows.append((len(cell.serialized()), 0))
            cell = scheduler.allocate_cover(direction, now=group)
            rows.append((len(cell.serialized()), 1))
        assert scheduler.cover_share(direction) == 0.25
    rng.shuffle(rows)
    return rows


def hist(rows, label):
    return Counter(size for size, actual in rows if actual == label)


def total_variation(rows):
    a, b = hist(rows, 0), hist(rows, 1)
    return sum((abs(Fraction(a[k], sum(a.values())) -
                    Fraction(b[k], sum(b.values()))) for k in a.keys() | b.keys()),
               Fraction(0)) / 2


def evaluate(train, heldout):
    genuine, cover = hist(train, 0), hist(train, 1)
    # Equal-prior empirical size-only classifier; ties predict genuine.
    def predict(size):
        return int(Fraction(cover[size], sum(cover.values())) >
                   Fraction(genuine[size], sum(genuine.values())))
    recalls = [Fraction(sum(predict(s) == label for s, y in heldout if y == label),
                        sum(y == label for _, y in heldout)) for label in (0, 1)]
    accuracy = Fraction(sum(predict(s) == y for s, y in heldout), len(heldout))
    return (sum(recalls) / 2, accuracy)


class CellLengthEvidence(unittest.TestCase):
    def test_independent_seed_cell_size_histograms(self):
        train, heldout = sample(20261203), sample(20261204)
        for rows in (train, heldout):
            self.assertEqual(hist(rows, 0), {CELL_BYTES: 192})
            self.assertEqual(hist(rows, 1), {CELL_BYTES: 64})
            self.assertEqual(total_variation(rows), 0)
        self.assertEqual(evaluate(train, heldout), (Fraction(1, 2), Fraction(3, 4)))
        print("CELL_LENGTH_EVIDENCE train=256 heldout=256 each=192/64 "
              "TV=0 balanced_accuracy=0.5 accuracy=0.75 "
              f"heldout_application_bytes={sum(s for s, _ in heldout)}")

    def test_positive_control_message_grouping(self):
        # Deliberately constructed counterexample: equal individual cell size
        # does not imply equal total size across observable grouped messages.
        # Not the PELAVIUM protocol, not a claim that grouping is observable.
        def control(seed):
            rng = random.Random(seed)
            rows = [(CELL_BYTES * 2, 0)] * 96 + [(CELL_BYTES, 1)] * 32
            rng.shuffle(rows)
            return rows
        train, heldout = control(11), control(12)
        self.assertEqual(total_variation(heldout), 1)
        self.assertEqual(evaluate(train, heldout), (1, 1))
        print("GROUPING_POSITIVE_CONTROL train=128 heldout=128 "
              "TV=1 balanced_accuracy=1 accuracy=1")


if __name__ == "__main__":
    unittest.main()
