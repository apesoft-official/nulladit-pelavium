"""RESEARCH ONLY: two-window quorum overlap; no production primitives.
See research/invictavium/2026-12-01/0000.md for model and provenance.
"""
import unittest
from itertools import combinations, product


def enumerate_quorums(n, q, f):
    quorums = list(map(frozenset, combinations(range(n), q)))
    faults = list(map(frozenset, combinations(range(n), f)))
    pairs = list(combinations(quorums, 2))
    static = mobile = 0
    for a, b in pairs:
        overlap = a & b
        static_possible = any(overlap <= c for c in faults)
        mobile_possible = any(overlap <= c | d for c, d in product(faults, repeat=2))
        assert static_possible == (len(overlap) <= f)
        assert mobile_possible == (len(overlap) <= 2*f)
        static += static_possible
        mobile += mobile_possible
    return len(pairs), static, mobile


class TwoWindowRecoveryModel(unittest.TestCase):
    def test_static_and_mobile_counterexamples(self):
        for n, q, f, expected in [
            (4, 3, 1, (6, 0, 6)),
            (5, 4, 1, (10, 0, 0)),
            (7, 5, 2, (210, 0, 210)),
            (8, 6, 2, (378, 0, 210)),
            (9, 7, 2, (630, 0, 0)),
        ]:
            with self.subTest(n=n, q=q, f=f):
                self.assertEqual(enumerate_quorums(n, q, f), expected)

    def test_availability_overlap_feasibility(self):
        for n in range(1, 30):
            for f in range(n):
                with self.subTest(n=n, f=f):
                    feasible = any(2*q-n > 2*f and q <= n-f
                                   for q in range(1, n+1))
                    self.assertEqual(feasible, n > 4*f)


if __name__ == "__main__":
    unittest.main()
