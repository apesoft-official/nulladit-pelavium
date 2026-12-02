"""Synthetic research only: temporal composition of binary observation masks."""
from collections import Counter
from fractions import Fraction
from itertools import product
import unittest


def distributions(secret, reuse):
    n = len(secret)
    return Counter(tuple(s ^ m for s, m in zip(secret, mask))
                   for mask in ((m,) * n for m in (0, 1))) if reuse else Counter(
        tuple(s ^ m for s, m in zip(secret, mask))
        for mask in product((0, 1), repeat=n))


def tv(p, q):
    return sum((abs(Fraction(p[k], p.total()) - Fraction(q[k], q.total()))
                for k in p.keys() | q.keys()), Fraction(0)) / 2


class TemporalLeakage(unittest.TestCase):
    def test_single_window(self):
        for reuse in (False, True):
            self.assertEqual(tv(distributions((0,), reuse), distributions((1,), reuse)), 0)

    def test_reuse_leaks_change(self):
        self.assertEqual(tv(distributions((0, 0), True), distributions((0, 1), True)), 1)

    def test_global_complement_ambiguity(self):
        self.assertEqual(tv(distributions((0, 0, 1), True), distributions((1, 1, 0), True)), 0)

    def test_fresh_independent_masks(self):
        for n in range(1, 7):
            baseline = distributions((0,) * n, False)
            for s in product((0, 1), repeat=n):
                self.assertEqual(tv(baseline, distributions(s, False)), 0)

    def test_reuse_equivalence_classes(self):
        for n in range(1, 7):
            states = list(product((0, 1), repeat=n))
            for s in states:
                for t in states:
                    equivalent = s == t or all(a != b for a, b in zip(s, t))
                    self.assertEqual(tv(distributions(s, True), distributions(t, True)),
                                     0 if equivalent else 1)


if __name__ == '__main__':
    unittest.main()
