"""Research only: exact additive cover count range, no real traffic."""
import itertools
import unittest


def optimal_range(counts, budget):
    """Minimize range with at most budget nonnegative integer additions."""
    maximum = max(counts)
    lo, hi = min(counts), maximum
    while lo < hi:
        mid = (lo + hi + 1) // 2
        cost = sum(max(0, mid - x) for x in counts)
        if cost <= budget:
            lo = mid
        else:
            hi = mid - 1
    return maximum - lo


def brute_range(counts, budget):
    return min(max(y) - min(y)
               for d in itertools.product(range(budget + 1), repeat=len(counts))
               if sum(d) <= budget
               for y in [tuple(x + z for x, z in zip(counts, d))])


class BudgetedRangeTests(unittest.TestCase):
    def test_four_account_example(self):
        self.assertEqual(optimal_range((12, 0, 0, 0), 12), 8)

    def test_exact_equalization(self):
        self.assertEqual(optimal_range((12, 0, 0, 0), 36), 0)

    def test_excess_budget_need_not_be_spent(self):
        self.assertEqual(optimal_range((2, 2, 2), 5), 0)

    def test_zero_budget(self):
        self.assertEqual(optimal_range((1, 5, 3), 0), 4)

    def test_exhaustive_small_vectors(self):
        for counts in itertools.product(range(5), repeat=3):
            for budget in range(7):
                self.assertEqual(optimal_range(counts, budget),
                                 brute_range(counts, budget), (counts, budget))


if __name__ == '__main__':
    unittest.main()
