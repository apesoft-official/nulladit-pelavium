"""Research only: exact prevalence bounds under missing synthetic observations."""
from fractions import Fraction
from itertools import product
import unittest


def prevalence_bounds(observed_events, observed_clear, missing):
    counts = (observed_events, observed_clear, missing)
    if any(type(x) is not int or x < 0 for x in counts) or sum(counts) == 0:
        raise ValueError('nonnegative integer counts and nonempty population required')
    total = sum(counts)
    return Fraction(observed_events, total), Fraction(observed_events + missing, total)


class MissingObservationTests(unittest.TestCase):
    def test_bounds_sharp_by_enumeration(self):
        for events, clear, missing in [(1, 11, 8), (0, 4, 6), (3, 0, 5)]:
            possibilities = {Fraction(events + sum(bits), events + clear + missing)
                             for bits in product((0, 1), repeat=missing)}
            self.assertEqual(prevalence_bounds(events, clear, missing),
                             (min(possibilities), max(possibilities)))
            self.assertEqual(len(possibilities), missing + 1)

    def test_missing_is_not_evidence(self):
        self.assertEqual(prevalence_bounds(2, 78, 20), (Fraction(1, 50), Fraction(11, 50)))
        self.assertEqual(prevalence_bounds(2, 98, 0), (Fraction(1, 50), Fraction(1, 50)))
        self.assertEqual(prevalence_bounds(0, 0, 100), (0, 1))

    def test_invalid_counts_rejected(self):
        for counts in [(0, 0, 0), (-1, 1, 1), (True, 1, 1), (1.5, 2, 3)]:
            with self.assertRaises(ValueError):
                prevalence_bounds(*counts)


if __name__ == '__main__':
    unittest.main()
