"""RESEARCH ONLY — NOT DEPLOYED. Synthetic failure-rate calibration.
NODSEL: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
Reference: https://doi.org/10.1001/jama.1983.03330370053031
Assumption: independent equal-risk Bernoulli units; within-cluster outcomes may
be identical. Fixed deterministic mutation cases do not meet this assumption.
No inference about production privacy, attribution, or cryptographic strength.
"""
import math
import unittest


def upper_zero_events(n, alpha=0.05):
    if type(n) is not int or n < 1 or not 0 < alpha < 1:
        raise ValueError('invalid sample size or significance')
    return -math.expm1(math.log(alpha) / n)


def required_units(target, alpha=0.05):
    if not 0 < target < 1 or not 0 < alpha < 1:
        raise ValueError('invalid target or significance')
    return math.ceil(math.log(alpha) / math.log1p(-target))


class ZeroEventBounds(unittest.TestCase):
    def test_exact_tail(self):
        for n in (1, 10, 25, 250, 2995):
            self.assertAlmostEqual((1-upper_zero_events(n))**n, 0.05)

    def test_cluster_counterexample(self):
        # Ten independent clusters, 25 identical observations in each.
        # Zero event probability at true cluster risk 10% is 0.9**10,
        # not 0.9**250. Counting rows as independent is unjustified.
        self.assertGreater(0.9**10, 0.05)
        self.assertLess(0.9**250, 0.05)
        self.assertGreater(upper_zero_events(10), 0.25)
        self.assertLess(upper_zero_events(250), 0.012)

    def test_sample_size(self):
        n = required_units(0.001)
        self.assertEqual(n, 2995)
        self.assertLessEqual(upper_zero_events(n), 0.001)
        self.assertGreater(upper_zero_events(n-1), 0.001)

    def test_monotone(self):
        self.assertTrue(all(upper_zero_events(n) > upper_zero_events(n+1)
                            for n in range(1, 1000)))

    def test_invalid(self):
        for n in (0, -1, True, 1.5):
            with self.assertRaises(ValueError):
                upper_zero_events(n)
        for alpha in (0, 1, float('nan')):
            with self.assertRaises(ValueError):
                upper_zero_events(1, alpha)
        with self.assertRaises(ValueError):
            required_units(0)


if __name__ == '__main__':
    unittest.main()
