"""Synthetic joint recovery-transcript leakage; no production inputs."""
from collections import Counter
from fractions import Fraction
from itertools import product
import unittest


def distribution(secret, shared_mask, projection=lambda pair: pair):
    """Two abstract binary observables with individually uniform marginals."""
    pairs = [(r, r ^ secret) for r in (0, 1)] if shared_mask else [
        (r, s ^ secret) for r, s in product((0, 1), repeat=2)
    ]
    counts = Counter(map(projection, pairs))
    return {key: Fraction(count, len(pairs)) for key, count in counts.items()}


def total_variation(left, right):
    return sum(abs(left.get(key, 0) - right.get(key, 0)) for key in left.keys() | right.keys()) / 2


class JointMetadataTests(unittest.TestCase):
    def test_each_marginal_indistinguishable(self):
        for column in (0, 1):
            self.assertEqual(total_variation(
                distribution(0, True, lambda pair: pair[column]),
                distribution(1, True, lambda pair: pair[column])), 0)

    def test_joint_observation_perfectly_distinguishes_shared_mask(self):
        self.assertEqual(total_variation(distribution(0, True), distribution(1, True)), 1)

    def test_independent_masks_remove_joint_signal_in_model(self):
        self.assertEqual(total_variation(distribution(0, False), distribution(1, False)), 0)

    def test_uniform_equal_size_support_not_sufficient(self):
        left, right = distribution(0, True), distribution(1, True)
        self.assertEqual(sorted(left.values()), sorted(right.values()))
        self.assertFalse(left.keys() & right.keys())

    def test_all_distributions_normalized(self):
        for secret, shared in product((0, 1), (False, True)):
            self.assertEqual(sum(distribution(secret, shared).values()), 1)
