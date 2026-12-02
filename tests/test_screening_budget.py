"""RESEARCH ONLY — NOT DEPLOYED. Synthetic screening, not attribution.

Motivation: https://doi.org/10.1145/3777912.3839783 (IMC 2026 replication).
NODSEL: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
Model: under a global null, m predeclared tests have marginal false-alarm
probability at most p. Independence is required for the exact product formula,
not for the union bound. Candidate: preallocate a finite review budget alpha
across all declared tests, including repeated windows. No result authorizes
publication, identity inference or adverse action. Adaptive tests require
conditional validity or other separately reviewed error control. This is not
an operational detector, privacy guarantee or new cryptographic primitive.
"""
from fractions import Fraction as F
from itertools import product
import unittest


def independent_any(m, p):
    if m < 1 or not 0 <= p <= 1:
        raise ValueError('invalid screening model')
    return 1 - (1 - p) ** m


def union_budget(m, alpha):
    if m < 1 or not 0 <= alpha <= 1:
        raise ValueError('invalid review budget')
    return alpha / m


class ScreeningBudgetTests(unittest.TestCase):
    def test_independent_exact_enumeration(self):
        for m in range(1, 9):
            outcomes = list(product((0, 1), repeat=m))
            self.assertEqual(independent_any(m, F(1, 2)),
                             F(sum(any(x) for x in outcomes), len(outcomes)))

    def test_repeated_screening(self):
        self.assertGreater(independent_any(64, F(1, 100)), F(47, 100))
        self.assertLess(independent_any(64, F(1, 100)), F(48, 100))

    def test_dependence_counterexamples(self):
        # Same marginals, perfectly correlated or disjoint alerts.
        correlated = [(i < 1, i < 1) for i in range(100)]
        disjoint = [(i == 0, i == 1) for i in range(100)]
        for samples in (correlated, disjoint):
            self.assertEqual([sum(x[j] for x in samples) for j in (0, 1)], [1, 1])
        self.assertEqual(sum(any(x) for x in correlated), 1)
        self.assertEqual(sum(any(x) for x in disjoint), 2)

    def test_budget_allocation(self):
        for m in (1, 2, 64, 1000):
            p = union_budget(m, F(1, 20))
            self.assertEqual(m * p, F(1, 20))
            self.assertLessEqual(independent_any(m, p), F(1, 20))

    def test_invalid(self):
        for fn in (independent_any, union_budget):
            for m, p in ((0, F(1, 2)), (1, F(-1)), (1, F(2))):
                with self.assertRaises(ValueError):
                    fn(m, p)
