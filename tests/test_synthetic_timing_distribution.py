"""Research only: synthetic latency observation distributions, not measurements.
A timing observer distinguishes two equally likely classes. An equal mean
does not imply equal observable distributions. Quantization can conceal or
preserve the signal depending on the support. This is a defensive test
criterion, not a cryptographic construction or a production security claim.

Background: NIST FIPS 203; Kuo et al., PLoS One (2026-11-04),
doi:10.1371/journal.pone.0358974 (embedded ML-KEM physical leakage);
Ranney et al., arXiv:2606.31681 (hardware leakage, preprint).
No physical leakage measurements or real user data are used.
"""
from collections import Counter
from fractions import Fraction
import unittest


def distribution(samples):
    if not samples:
        raise ValueError("nonempty synthetic population required")
    return {x: Fraction(n, len(samples)) for x, n in Counter(samples).items()}


def distinguishing_success(a, b):
    p, q = distribution(a), distribution(b)
    tv = sum(abs(p.get(x, 0) - q.get(x, 0)) for x in p.keys() | q.keys()) / 2
    return (1 + tv) / 2


def quantize(samples, width):
    if width <= 0:
        raise ValueError("positive bucket width required")
    return [x // width for x in samples]


class SyntheticTimingDistributionTests(unittest.TestCase):
    def test_equal_mean_can_leak_perfectly(self):
        a, b = [10, 30], [20, 20]
        self.assertEqual(sum(a), sum(b))
        self.assertEqual(distinguishing_success(a, b), 1)

    def test_identical_distribution(self):
        self.assertEqual(distinguishing_success([10, 30], [30, 10]), Fraction(1, 2))

    def test_quantization_can_preserve_leakage(self):
        self.assertEqual(distinguishing_success(quantize([10, 30], 10),
                                                quantize([20, 20], 10)), 1)

    def test_quantization_can_remove_this_signal(self):
        self.assertEqual(distinguishing_success(quantize([10, 30], 40),
                                                quantize([20, 20], 40)), Fraction(1, 2))

    def test_overlapping_distributions(self):
        self.assertEqual(distinguishing_success([10, 20], [20, 30]), Fraction(3, 4))

    def test_reject_invalid_population(self):
        with self.assertRaises(ValueError):
            distinguishing_success([], [1])
        with self.assertRaises(ValueError):
            quantize([1], 0)
