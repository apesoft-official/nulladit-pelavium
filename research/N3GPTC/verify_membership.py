"""N3GPTC: finite-set membership verifier, not a network or cryptographic implementation."""
# SPDX-License-Identifier: Apache-2.0
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb
import unittest

OPERATORS = frozenset(range(8))
TEAMS = tuple(frozenset(t) for t in combinations(sorted(OPERATORS), 3))
PAIRS = tuple((a, b) for a in TEAMS for b in TEAMS if a.isdisjoint(b))
SUBGROUPS = tuple(
    frozenset(g)
    for size in range(9)
    for g in combinations(sorted(OPERATORS), size)
)


def choose(n, k):
    return comb(n, k) if n >= k else 0


def expected(f, k):
    return Fraction(choose(f, k), choose(len(OPERATORS), k))


def count_member_events(group):
    singles = sum(a <= group for a in TEAMS)
    pairs = sum(a | b <= group for a, b in PAIRS)
    return Fraction(singles, len(TEAMS)), Fraction(pairs, len(PAIRS))


class MembershipTests(unittest.TestCase):
    def test_enumeration_sizes(self):
        self.assertEqual(len(TEAMS), 56)
        self.assertEqual(len(PAIRS), 560)
        self.assertEqual(len(SUBGROUPS), 256)
        self.assertEqual(len(set(PAIRS)), 560)
        self.assertTrue(all(len(a) == len(b) == 3 and a.isdisjoint(b)
                            for a, b in PAIRS))

    def test_uniform_team_pair_unions(self):
        multiplicity = Counter(a | b for a, b in PAIRS)
        self.assertEqual(len(multiplicity), 28)
        self.assertEqual(set(multiplicity.values()), {20})
        self.assertTrue(all(len(union) == 6 for union in multiplicity))

    def test_every_fixed_group(self):
        for group in SUBGROUPS:
            with self.subTest(group=tuple(sorted(group))):
                self.assertEqual(
                    count_member_events(group),
                    (expected(len(group), 3), expected(len(group), 6)),
                )

    def test_highlighted_probabilities(self):
        for size, single, paired in (
            (3, Fraction(1, 56), Fraction(0)),
            (5, Fraction(10, 56), Fraction(0)),
            (6, Fraction(20, 56), Fraction(1, 28)),
            (7, Fraction(35, 56), Fraction(1, 4)),
            (8, Fraction(1), Fraction(1)),
        ):
            self.assertEqual(count_member_events(frozenset(range(size))),
                             (single, paired))


if __name__ == "__main__":
    unittest.main(verbosity=2)
