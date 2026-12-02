"""Synthetic shared-failure model; no cryptography or production inputs."""
from fractions import Fraction as F
from itertools import product
import unittest


def joint(c, a, b):
    return c + (1-c)*a*b


def enumerate_joint(c, a, b):
    total = F(0)
    for common, left, right in product((0, 1), repeat=3):
        weight = (c if common else 1-c)*(a if left else 1-a)*(b if right else 1-b)
        if (common or left) and (common or right):
            total += weight
    return total


class SharedFailureTests(unittest.TestCase):
    def test_exact_enumeration(self):
        for c, a, b in product((F(i, 10) for i in range(11)), repeat=3):
            self.assertEqual(joint(c, a, b), enumerate_joint(c, a, b))

    def test_common_cause_floor(self):
        self.assertEqual(joint(F(1, 1000), F(0), F(0)), F(1, 1000))

    def test_independent_limit(self):
        self.assertEqual(joint(F(0), F(1, 100), F(1, 100)), F(1, 10000))

    def test_marginal_product_underestimates(self):
        for c, a, b in product((F(i, 10) for i in range(11)), repeat=3):
            marginal_product = (c+(1-c)*a)*(c+(1-c)*b)
            self.assertEqual(joint(c, a, b)-marginal_product, c*(1-c)*(1-a)*(1-b))

    def test_perfect_common_failure(self):
        self.assertEqual(joint(F(1), F(0), F(0)), F(1))
