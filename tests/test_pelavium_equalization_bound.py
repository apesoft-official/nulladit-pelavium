"""Research only: exact additive-cover equalization in synthetic count vectors."""
import itertools
import unittest
from fractions import Fraction


def minimum_cover(counts):
    if not counts or any(x < 0 for x in counts):
        raise ValueError('nonempty nonnegative counts required')
    return len(counts) * max(counts) - sum(counts)


def required_fraction(counts):
    total = sum(counts)
    cover = minimum_cover(counts)
    return Fraction(cover, total + cover) if total + cover else Fraction(0)


class EqualizationBoundTests(unittest.TestCase):
    def test_equal_counts(self):
        self.assertEqual(minimum_cover((3, 3, 3)), 0)
        self.assertEqual(required_fraction((0, 0)), 0)

    def test_single_busy_account(self):
        for n in range(2, 21):
            counts = (12,) + (0,) * (n - 1)
            self.assertEqual(minimum_cover(counts), 12 * (n - 1))
            self.assertEqual(required_fraction(counts), Fraction(n - 1, n))

    def test_half_budget_counterexample(self):
        self.assertEqual(required_fraction((12, 0, 0, 0)), Fraction(3, 4))
        self.assertGreater(minimum_cover((12, 0, 0, 0)), 12)

    def test_quarter_budget_example(self):
        self.assertEqual(required_fraction((4, 4, 4, 0)), Fraction(1, 4))
        self.assertGreater(required_fraction((4, 4, 0, 0)), Fraction(1, 4))

    def test_exhaustive_constructive_bound(self):
        for counts in itertools.product(range(5), repeat=4):
            need = minimum_cover(counts)
            target = max(counts)
            padding = tuple(target - x for x in counts)
            self.assertEqual(sum(padding), need)
            self.assertEqual(len(set(x + y for x, y in zip(counts, padding))), 1)
            for lower_budget in range(need):
                self.assertLess(sum(counts) + lower_budget, len(counts) * target)


if __name__ == '__main__':
    unittest.main()
