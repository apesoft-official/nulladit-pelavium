"""RESEARCH ONLY — finite synthetic evidence-review budget, no real events."""
from fractions import Fraction as F
from itertools import product
import unittest


def independent_flags(n, p, threshold):
    return sum((p**sum(bits) * (1-p)**(n-sum(bits))
                for bits in product((0, 1), repeat=n)
                if sum(bits) >= threshold), F(0))


def empirical_flags(paths, threshold):
    return F(sum(sum(bits) >= threshold for bits in paths), len(paths))


class ReviewBudgetTests(unittest.TestCase):
    def test_repeated_single_flag_inflation(self):
        self.assertEqual(independent_flags(4, F(1, 10), 1), F(3439, 10000))
        self.assertEqual(independent_flags(4, F(1, 10), 2), F(523, 10000))

    def test_correlated_counterexamples(self):
        shared = [(1,)*4] + [(0,)*4]*9
        disjoint = [tuple(int(i == j) for i in range(4)) for j in range(4)] + [(0,)*4]*6
        for paths in (shared, disjoint):
            for i in range(4):
                self.assertEqual(F(sum(row[i] for row in paths), len(paths)), F(1,10))
        self.assertEqual(empirical_flags(shared, 2), F(1,10))
        self.assertEqual(empirical_flags(disjoint, 1), F(2,5))

    def test_budget_robust_to_dependence(self):
        # Four marginal error bounds of 1/40; union bound <= 1/10.
        p = F(1,40)
        shared = [(1,)*4] + [(0,)*4]*39
        disjoint = [tuple(int(i == j) for i in range(4)) for j in range(4)] + [(0,)*4]*36
        for paths in (shared, disjoint):
            for i in range(4):
                self.assertEqual(F(sum(row[i] for row in paths), len(paths)), p)
            self.assertLessEqual(empirical_flags(paths, 1), 4*p)
        self.assertLessEqual(independent_flags(4,p,1), 4*p)
        self.assertEqual(empirical_flags(disjoint,1), F(1,10))

    def test_budget_exhaustion_not_a_negative_finding(self):
        # A fifth look is outside a precommitted four-look design.
        self.assertGreater(independent_flags(5,F(1,40),1), F(1,10))


if __name__ == '__main__':
    unittest.main()
