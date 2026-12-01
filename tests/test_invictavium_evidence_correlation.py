"""Synthetic evidence correlation; no user data, monitoring or crypto implementation."""
from fractions import Fraction as F
from itertools import product
import unittest


def evidence_rows(shared=False):
    for x, r, s in product(range(100), range(10), range(10)):
        violation = x == 0
        threshold = 9 if violation else 1
        yield violation, r < threshold, (r if shared else s) < threshold


def precision(rows, both=False):
    positive = [x for x, a, b in rows if a and (b or not both)]
    return F(sum(positive), len(positive))


class EvidenceCorrelationTests(unittest.TestCase):
    def test_single_signal(self):
        self.assertEqual(precision(evidence_rows()), F(1, 12))

    def test_conditionally_independent_signals(self):
        self.assertEqual(precision(evidence_rows(), both=True), F(9, 20))

    def test_common_cause_removes_improvement(self):
        self.assertEqual(precision(evidence_rows(shared=True), both=True), F(1, 12))

    def test_independent_signals_still_include_innocent_events(self):
        self.assertEqual(sum(not x and a and b for x, a, b in evidence_rows()), 99)
        self.assertEqual(sum(x and a and b for x, a, b in evidence_rows()), 81)
