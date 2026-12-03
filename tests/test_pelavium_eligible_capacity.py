"""Research only: synthetic two-node capacity, no live traffic or crypto."""
import itertools
import unittest


def feasible(a, b, flexible, c1, c2):
    """One window, unit-cost jobs; a/b are pinned to node 1/2."""
    return a <= c1 and b <= c2 and a + b + flexible <= c1 + c2


def oracle(a, b, flexible, c1, c2):
    return any(a + x <= c1 and b + flexible - x <= c2
               for x in range(flexible + 1))


class EligibleCapacityTests(unittest.TestCase):
    def test_exhaustive(self):
        for a, b, f, c1, c2 in itertools.product(range(6), repeat=5):
            self.assertEqual(feasible(a, b, f, c1, c2), oracle(a, b, f, c1, c2))

    def test_total_capacity_is_not_sufficient(self):
        self.assertLessEqual(5 + 1, 3 + 5)
        self.assertFalse(feasible(5, 1, 0, 3, 5))

    def test_flexible_work_fills_residual(self):
        self.assertTrue(feasible(2, 1, 5, 3, 5))
        self.assertFalse(feasible(2, 1, 6, 3, 5))

    def test_offline_pinned_node(self):
        self.assertFalse(feasible(1, 0, 0, 0, 5))
        self.assertTrue(feasible(0, 0, 5, 0, 5))

    def test_reserved_capacity(self):
        # A fixed control/evidence reservation reduces usable message slots.
        self.assertTrue(feasible(3, 1, 0, 4, 4))
        self.assertFalse(feasible(3, 1, 0, 4 - 2, 4 - 2))


if __name__ == '__main__':
    unittest.main()
