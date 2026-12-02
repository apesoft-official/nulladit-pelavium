import itertools
import unittest


def minimum_overlap(n, q):
    return max(0, 2 * q - n)


class QuorumIntersectionTests(unittest.TestCase):
    def test_exhaustive_overlap(self):
        pairs = 0
        for n in range(1, 9):
            for q in range(1, n + 1):
                sets = [frozenset(s) for s in itertools.combinations(range(n), q)]
                overlaps = [len(a & b) for a in sets for b in sets]
                pairs += len(overlaps)
                self.assertEqual(min(overlaps), minimum_overlap(n, q))
        print('ordered quorum pairs:', pairs)

    def test_honest_intersection(self):
        self.assertGreater(minimum_overlap(10, 7), 3)

    def test_unsafe_threshold(self):
        a, b = set(range(6)), set(range(4, 10))
        self.assertEqual(a & b, {4, 5})
        self.assertLessEqual(len(a & b), 3)

    def test_availability_boundary(self):
        self.assertEqual([q for q in range(1, 11)
                          if minimum_overlap(10, q) > 3 and q <= 10 - 3], [7])
        self.assertEqual([q for q in range(1, 11)
                          if minimum_overlap(10, q) > 3 and q <= 10 - 4], [])

    def test_membership_change_counterexample(self):
        a, b = set(range(7)), set(range(10, 17))
        self.assertFalse(a & b)


if __name__ == '__main__':
    unittest.main()
