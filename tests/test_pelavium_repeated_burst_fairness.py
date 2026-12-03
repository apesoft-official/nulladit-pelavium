"""Synthetic scheduling model only; no production code or traffic."""
from collections import Counter
from itertools import permutations, product
from fractions import Fraction
import unittest

class RepeatedBurstFairness(unittest.TestCase):
    def test_equal_expected_delay_is_not_equal_realized_delay(self):
        counts = Counter(map(sum, product(range(4), repeat=4)))
        self.assertEqual(sum(counts.values()), 256)
        self.assertEqual(sum(k*v for k,v in counts.items()), 6*256)
        self.assertEqual(sum(v for k,v in counts.items() if k>6), 106)
        self.assertEqual(counts[12], 1)

    def test_joint_equal_service_probability(self):
        orders = tuple(permutations(range(4)))
        equal = sum(all(sum(row[i] for row in seq)==6 for i in range(4))
                    for seq in product(orders, repeat=4))
        self.assertEqual(equal, 2520)
        self.assertEqual(Fraction(equal, len(orders)**4), Fraction(35,4608))

    def test_rotating_order_model(self):
        for initial in permutations(range(4)):
            orders = [initial[k:]+initial[:k] for k in range(4)]
            self.assertEqual([sum(row[i] for row in orders) for i in range(4)], [6]*4)
            self.assertEqual(sum(map(sum, orders)),24)

if __name__ == "__main__":
    unittest.main()
