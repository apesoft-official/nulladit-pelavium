"""Research only: exact randomized-response joint leakage; no production mechanism."""
from fractions import Fraction
from itertools import product
from collections import Counter
import unittest

from test_invictavium_entropy_dependence import guessing_probability


def report(bit, draw):
    return bit ^ (draw == 0)  # truth with probability 3/4 for uniform draw 0..3


def conditional_reports(bits, reuse):
    return Counter(tuple(report(b, d) for b, d in zip(bits, draws))
                   for base in product(range(4), repeat=1 if reuse else len(bits))
                   for draws in (base * len(bits) if reuse else base,))


class RandomnessPrivacyTests(unittest.TestCase):
    def test_single_report_likelihood_ratio(self):
        a, b = (conditional_reports((bit,), False) for bit in (0, 1))
        self.assertEqual(max(Fraction(a[y], b[y]) for y in a), 3)

    def test_fresh_repeated_reports_compose(self):
        for n in range(1, 6):
            a, b = (conditional_reports((bit,) * n, False) for bit in (0, 1))
            self.assertEqual(max(Fraction(a[y], b[y]) for y in a), 3 ** n)
        for n, expected in ((1, Fraction(3, 4)), (3, Fraction(27, 32)), (5, Fraction(459, 512))):
            rows = [(bit, y) for bit in (0, 1) for y, count in conditional_reports((bit,) * n, False).items() for _ in range(count)]
            self.assertEqual(guessing_probability(rows), expected)

    def test_reusing_noise_on_distinct_inputs_reveals_relation(self):
        for reuse, expected in ((False, Fraction(5, 8)), (True, Fraction(1))):
            rows = [(a ^ b, y) for a, b in product((0, 1), repeat=2) for y, count in conditional_reports((a, b), reuse).items() for _ in range(count)]
            self.assertEqual(guessing_probability(rows), expected)

    def test_reused_noise_breaks_joint_neighbor_privacy(self):
        a = conditional_reports((0, 0), True)
        b = conditional_reports((0, 1), True)
        self.assertFalse(set(a) & set(b))
        self.assertEqual(set(conditional_reports((0, 0), False)), set(conditional_reports((0, 1), False)))


if __name__ == '__main__':
    unittest.main()
