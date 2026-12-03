"""Research only, synthetic events. Not a deployed evidence classifier."""
from collections import Counter
from fractions import Fraction
import unittest


def counts(q):
    return Counter((x == 0, y == 0, (x + y) % q == 0)
                   for x in range(q) for y in range(q))


class PairwiseDependenceTests(unittest.TestCase):
    def test_equal_marginals(self):
        q = 101
        c = counts(q)
        for i in range(3):
            self.assertEqual(sum(n for k, n in c.items() if k[i]), q)

    def test_pairwise_independence(self):
        q = 101
        c = counts(q)
        for i, j in ((0, 1), (0, 2), (1, 2)):
            self.assertEqual(sum(n for k, n in c.items() if k[i] and k[j]), 1)

    def test_triple_not_independent(self):
        q = 101
        c = counts(q)
        actual = Fraction(c[True, True, True], q*q)
        expected_if_mutually_independent = Fraction(1, q**3)
        self.assertEqual(actual / expected_if_mutually_independent, q)


if __name__ == '__main__':
    unittest.main()
