"""Research-only finite quorum intersection model; no cryptography or live data."""
from itertools import combinations
import unittest


def conflicts(n, q, f):
    quorums = [frozenset(x) for x in combinations(range(n), q)]
    pairs = list(combinations(quorums, 2))
    return sum(len(a & b) <= f for a, b in pairs), len(pairs)


class RecoveryQuorumTests(unittest.TestCase):
    def test_two_of_three_with_one_equivocator(self):
        self.assertEqual(conflicts(3, 2, 1), (3, 3))

    def test_three_of_four_with_one_equivocator(self):
        self.assertEqual(conflicts(4, 3, 1), (0, 6))

    def test_two_compromised_failure_domains(self):
        self.assertEqual(conflicts(4, 3, 2), (6, 6))

    def test_half_quorum(self):
        self.assertEqual(conflicts(4, 2, 1), (15, 15))

    def test_intersection_bound(self):
        for n in range(2, 9):
            for q in range(1, n + 1):
                for f in range(q):
                    with self.subTest(n=n, q=q, f=f):
                        self.assertEqual(bool(conflicts(n, q, f)[0]),
                                         2 * q - n <= f and q < n)


if __name__ == "__main__":
    unittest.main()
