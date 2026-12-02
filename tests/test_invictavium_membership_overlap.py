"""Research only: cross-configuration checkpoint intersections."""
from itertools import combinations
import unittest


def subsets(members, threshold):
    return tuple(map(frozenset, combinations(sorted(members), threshold)))


def minimum_overlap(old, new, a, b):
    return min(len(x & y) for x in subsets(old, a) for y in subsets(new, b))


class MembershipOverlap(unittest.TestCase):
    def test_one_replacement_breaks_static_three_of_four_bound(self):
        self.assertEqual(minimum_overlap(set(range(4)), set(range(1, 5)), 3, 3), 1)

    def test_four_of_five_one_replacement(self):
        self.assertEqual(minimum_overlap(set(range(5)), set(range(1, 6)), 4, 4), 2)

    def test_disjoint_membership(self):
        self.assertEqual(minimum_overlap({0, 1, 2}, {3, 4, 5}, 3, 3), 0)

    def test_general_bound(self):
        for n in range(1, 6):
            for m in range(1, 6):
                for overlap in range(min(n, m) + 1):
                    old = set(range(n))
                    new = set(range(n-overlap, n-overlap+m))
                    for a in range(1, n+1):
                        for b in range(1, m+1):
                            self.assertEqual(minimum_overlap(old, new, a, b),
                                             max(0, a+b-len(old | new)))

    def test_static_fault_budget_requires_cross_configuration_intersection(self):
        old, new = set(range(4)), set(range(1, 5))
        for bad in subsets(old | new, 1):
            possible = any(x & y <= bad for x in subsets(old, 3) for y in subsets(new, 3))
            self.assertEqual(possible, bool(bad & old & new))


if __name__ == '__main__':
    unittest.main()
