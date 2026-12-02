"""RESEARCH ONLY -- NOT DEPLOYED. Synthetic exact joint-distribution gate.

Threat model: passive observer sees two binary metadata features, e.g. a
size bucket and a time bucket. Classes have equal prior probability and
represent synthetic genuine/cover envelopes or evidence publication events.
This is a finite counterexample, not a production anonymity proof.
See https://arxiv.org/abs/2609.19036 for structured leakage accounting.
"""
from collections import Counter
from fractions import Fraction
import unittest


def distribution(samples):
    counts = Counter(samples)
    if not counts:
        raise ValueError('empty distribution')
    total = sum(counts.values())
    return {k: Fraction(v, total) for k, v in counts.items()}


def tv(left, right):
    p, q = distribution(left), distribution(right)
    return sum((abs(p.get(k, 0) - q.get(k, 0)) for k in p.keys() | q.keys()), Fraction()) / 2


def bayes_accuracy(left, right):
    return (1 + tv(left, right)) / 2


def joint_gate(left, right, limit):
    if not isinstance(limit, Fraction) or not 0 <= limit <= 1:
        raise ValueError('invalid leakage budget')
    return tv(left, right) <= limit


class JointObservableLeakage(unittest.TestCase):
    def setUp(self):
        self.a = [(0, 0), (1, 1)]
        self.b = [(0, 1), (1, 0)]

    def test_marginals_hide_perfect_joint_leakage(self):
        for axis in (0, 1):
            self.assertEqual(tv([x[axis] for x in self.a], [x[axis] for x in self.b]), 0)
        self.assertEqual(bayes_accuracy(self.a, self.b), 1)

    def test_matching_joint_distribution(self):
        matched = self.a + self.b
        self.assertEqual(bayes_accuracy(matched, list(reversed(matched))), Fraction(1, 2))
        self.assertTrue(joint_gate(matched, matched, Fraction(0)))

    def test_partial_mixing(self):
        # Independent class-neutral mixing is simulated by equal counts of
        # each joint symbol plus two class-dependent observations.
        neutral = self.a + self.b
        self.assertEqual(tv(self.a + neutral, self.b + neutral), Fraction(1, 3))
        self.assertEqual(bayes_accuracy(self.a + neutral, self.b + neutral), Fraction(2, 3))

    def test_joint_gate_rejects_marginal_only_success(self):
        self.assertFalse(joint_gate(self.a, self.b, Fraction(1, 10)))
        self.assertFalse(joint_gate(self.a + self.a + self.b, self.b + self.a + self.b, Fraction(1, 4)))

    def test_normalization_and_symmetry(self):
        self.assertEqual(tv(self.a, self.a * 7), 0)
        self.assertEqual(tv(self.a, self.b), tv(self.b, self.a))

    def test_invalid_inputs_fail_closed(self):
        for limit in (Fraction(-1), Fraction(2), 0.1):
            with self.assertRaises(ValueError):
                joint_gate(self.a, self.b, limit)
        with self.assertRaises(ValueError):
            joint_gate([], self.b, Fraction(0))


if __name__ == '__main__':
    unittest.main()
