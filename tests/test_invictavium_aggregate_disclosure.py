"""Research-only synthetic model of evidence-count disclosure, not a protocol."""
from fractions import Fraction
from itertools import product
import unittest

from test_invictavium_entropy_dependence import guessing_probability


def observations(size, release):
    return [(bits[0], release(bits)) for bits in product((0, 1), repeat=size)]


class AggregateDisclosureTests(unittest.TestCase):
    def test_single_exact_count_leaks_even_without_identifiers(self):
        for size, expected in ((2, Fraction(3, 4)), (3, Fraction(3, 4)),
                               (4, Fraction(11, 16)), (8, Fraction(163, 256))):
            self.assertEqual(guessing_probability(observations(size, sum)), expected)

    def test_neighboring_exact_counts_reveal_one_bit(self):
        for size in range(2, 9):
            self.assertEqual(guessing_probability(observations(
                size, lambda bits: (sum(bits), sum(bits[1:])))), Fraction(1))

    def test_disjoint_unrelated_counts_do_not_add_leakage(self):
        self.assertEqual(guessing_probability(observations(8, lambda b: sum(b[:4]))),
                         guessing_probability(observations(8, lambda b: (sum(b[:4]), sum(b[4:])))))

    def test_fixed_size_publication_without_count_in_model(self):
        self.assertEqual(guessing_probability(observations(8, lambda b: 'fixed')), Fraction(1, 2))

    def test_threshold_suppression_is_not_a_privacy_guarantee(self):
        self.assertEqual(guessing_probability(observations(4, lambda b: sum(b) if sum(b) >= 2 else 'suppressed')),
                         Fraction(11, 16))


if __name__ == '__main__':
    unittest.main()
