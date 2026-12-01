"""Finite synthetic review-selection model; no real evidence or identities."""
from fractions import Fraction
from itertools import product
import unittest


def patterns():
    # One positive signal in ten equiprobable innocent trials per check.
    return product(range(10), repeat=3)


class ReviewSelectionTests(unittest.TestCase):
    def test_unselected_review_baseline(self):
        rows = list(patterns())
        self.assertEqual(Fraction(sum(a == 0 for a, _, _ in rows), len(rows)), Fraction(1, 10))

    def test_selection_changes_reference_population(self):
        rows = [r for r in patterns() if 0 in r]
        self.assertEqual(len(rows), 271)
        self.assertEqual(Fraction(sum(a == 0 for a, _, _ in rows), len(rows)), Fraction(100, 271))

    def test_independent_holdout_preserves_conditional_bound(self):
        rows = [r for r in patterns() if 0 in r[:2]]
        self.assertEqual(len(rows), 190)
        self.assertEqual(Fraction(sum(c == 0 for _, _, c in rows), len(rows)), Fraction(1, 10))

    def test_shared_cause_breaks_holdout_assumption(self):
        rows = [(a, b, a) for a, b in product(range(10), repeat=2) if a == 0 or b == 0]
        self.assertEqual(Fraction(sum(c == 0 for _, _, c in rows), len(rows)), Fraction(10, 19))


if __name__ == '__main__':
    unittest.main()
