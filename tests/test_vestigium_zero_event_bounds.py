"""RESEARCH ONLY: synthetic zero-event inference, not production risk."""
import math
import unittest
from fractions import Fraction


def zero_event_upper(n, alpha=0.05):
    if not isinstance(n, int) or n <= 0 or not 0 < alpha < 1:
        raise ValueError('positive trial count and 0 < alpha < 1 required')
    return -math.expm1(math.log(alpha) / n)


class ZeroEventBounds(unittest.TestCase):
    def test_exact_inversion(self):
        for n in (1, 2, 10, 100, 1000, 1000000):
            for alpha in (0.01, 0.05, 0.1):
                p = zero_event_upper(n, alpha)
                self.assertAlmostEqual(n * math.log1p(-p), math.log(alpha), places=12)

    def test_three_over_n_is_conservative(self):
        for n in range(1, 10001):
            self.assertLessEqual(zero_event_upper(n), 3 / n)

    def test_repeated_observation_is_not_independent(self):
        p = Fraction(1, 10)
        independent = (1 - p) ** 100
        repeated_same_draw = 1 - p
        self.assertLess(independent, Fraction(1, 20))
        self.assertGreater(repeated_same_draw, Fraction(1, 20))

    def test_required_sample_size(self):
        n = math.ceil(math.log(0.05) / math.log1p(-0.001))
        self.assertEqual(n, 2995)
        self.assertLessEqual(zero_event_upper(n), 0.001)
        self.assertGreater(zero_event_upper(n - 1), 0.001)

    def test_invalid_inputs(self):
        for n, alpha in ((0, 0.05), (-1, 0.05), (1, 0), (1, 1)):
            with self.assertRaises(ValueError):
                zero_event_upper(n, alpha)
