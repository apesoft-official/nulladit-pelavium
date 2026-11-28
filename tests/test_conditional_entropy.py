"""Synthetic entropy counterexamples for PELAVIUM/VESTIGIUM, not production RNG.

Model: each row (secret, public observation) has equal probability. The
observer's optimal one-guess success is sum_y max_x P(X=x,Y=y).
A uniform marginal does not establish unpredictability given observations.
Independent blindings cannot be inferred from repeated marginal tests.
A candidate release criterion is conditional unpredictability under an
explicit observer model, not a histogram test. No actual secrets or data.
Background: NIST SP 800-90B (doi:10.6028/NIST.SP.800-90B), Hahn et al.
(2026-10-05, arXiv:2610.05766, preprint on quantum side information).
This finite classical model is not a quantum proof, an entropy estimator,
a production commitment scheme or authorization for evidence collection.
"""
from collections import Counter, defaultdict
from fractions import Fraction
import unittest


def guess_probability(rows):
    rows = list(rows)
    if not rows:
        raise ValueError("nonempty synthetic population required")
    groups = defaultdict(Counter)
    for secret, observation in rows:
        groups[observation][secret] += 1
    return Fraction(sum(max(group.values()) for group in groups.values()), len(rows))


class ConditionalEntropyTests(unittest.TestCase):
    def test_uniform_secret_no_observation(self):
        self.assertEqual(guess_probability((x, None) for x in range(16)), Fraction(1, 16))

    def test_uniform_secret_public_copy(self):
        self.assertEqual(guess_probability((x, x) for x in range(16)), 1)

    def test_one_public_bit_doubles_guess_probability(self):
        self.assertEqual(guess_probability((x, x & 1) for x in range(16)), Fraction(1, 8))

    def test_independent_blindings(self):
        self.assertEqual(guess_probability(((x, y), None) for x in range(16) for y in range(16)), Fraction(1, 256))

    def test_reused_blinding_does_not_add_entropy(self):
        self.assertEqual(guess_probability(((x, x), None) for x in range(16)), Fraction(1, 16))
        self.assertEqual(guess_probability((x, x) for x in range(16)), 1)

    def test_biased_observation_groups_weighted_by_frequency(self):
        self.assertEqual(guess_probability([(0, 0), (0, 0), (1, 0), (1, 1)]), Fraction(3, 4))

    def test_empty_rejected(self):
        with self.assertRaises(ValueError):
            guess_probability([])


if __name__ == '__main__':
    unittest.main()
