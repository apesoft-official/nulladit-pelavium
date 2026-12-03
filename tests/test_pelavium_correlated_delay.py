"""Research-only synthetic delay model, not a misconduct classifier."""
from fractions import Fraction
from itertools import product
import unittest


class CorrelatedDelay(unittest.TestCase):
    def test_equal_marginals_different_joint_tail(self):
        # Ten equally likely latent states: one is a benign delay.
        independent = list(product(range(10), repeat=3))
        shared = [(i, i, i) for i in range(10)]
        for samples in (independent, shared):
            for column in range(3):
                self.assertEqual(Fraction(sum(s[column] == 0 for s in samples), len(samples)), Fraction(1, 10))
        self.assertEqual(Fraction(sum(s == (0, 0, 0) for s in independent), len(independent)), Fraction(1, 1000))
        self.assertEqual(Fraction(sum(s == (0, 0, 0) for s in shared), len(shared)), Fraction(1, 10))

    def test_one_percent_illustrative_model(self):
        p = Fraction(1, 100)
        self.assertEqual(p / p**3, 10000)
        self.assertEqual(p**3, Fraction(1, 1000000))

    def test_no_independence_assumption_bounds(self):
        # For three events with equal marginal p, the joint probability
        # can be as high as p and as low as max(0, 3*p-2).
        p = Fraction(1, 100)
        self.assertEqual((max(0, 3*p-2), p), (0, Fraction(1, 100)))
        disjoint = [(i == 0, i == 1, i == 2) for i in range(100)]
        self.assertTrue(all(sum(row) <= 1 for row in disjoint))
        self.assertEqual([sum(row[j] for row in disjoint) for j in range(3)], [1, 1, 1])


if __name__ == '__main__':
    unittest.main()
