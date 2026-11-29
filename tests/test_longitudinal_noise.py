"""RESEARCH ONLY — NOT DEPLOYED. Synthetic longitudinal leakage model.
Production reference: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
A balanced binary secret is fixed across n observations, each flipped with
probability p. Compare independent flips with a single persistent flip.
The optimal success probability is the sum of the larger joint probability
for each observation sequence. No real traffic, identities or cryptography.
Reference: https://arxiv.org/abs/2605.01616 (longitudinal traffic preprint).
Candidate evaluation rule: predeclare observation horizon and dependence model;
measure linked transcripts jointly, not only one event. Persistent noise is
only a counterexample, not a recommendation (linkability and other leakage
may worsen). For VESTIGIUM review repeated disclosure jointly; never falsify
underlying evidence. Independent review and separate approval required.
"""
from fractions import Fraction as F
from itertools import product
from math import comb
import unittest


def optimal_success(n, p, persistent=False):
    total = F(0)
    for y in product((0, 1), repeat=n):
        weights = []
        for s in (0, 1):
            k = sum(bit != s for bit in y)
            if persistent:
                likelihood = (1-p) if k == 0 else p if k == n else F(0)
            else:
                likelihood = p**k * (1-p)**(n-k)
            weights.append(likelihood / 2)
        total += max(weights)
    return total


class LongitudinalNoiseTests(unittest.TestCase):
    def test_single_observation_identical(self):
        for persistent in (False, True):
            self.assertEqual(optimal_success(1, F(1, 4), persistent), F(3, 4))

    def test_independent_repetitions_increase_accuracy(self):
        self.assertEqual(optimal_success(3, F(1, 4)), F(27, 32))
        self.assertEqual(optimal_success(5, F(1, 4)), F(459, 512))
        self.assertGreater(optimal_success(9, F(1, 4)), F(19, 20))

    def test_persistent_flip_does_not_amplify_in_this_model(self):
        for n in range(1, 10):
            self.assertEqual(optimal_success(n, F(1, 4), True), F(3, 4))

    def test_negative_and_positive_controls(self):
        for persistent in (False, True):
            self.assertEqual(optimal_success(5, F(1, 2), persistent), F(1, 2))
            self.assertEqual(optimal_success(5, F(0), persistent), F(1))

    def test_odd_length_binomial_cross_check(self):
        for n in (1, 3, 5, 7, 9):
            for p in (F(1, 10), F(1, 4), F(2, 5)):
                expected = sum(comb(n, k)*p**k*(1-p)**(n-k)
                               for k in range(n//2+1))
                self.assertEqual(optimal_success(n, p), expected)


if __name__ == '__main__':
    unittest.main()
