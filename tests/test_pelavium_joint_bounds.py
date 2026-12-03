"""RESEARCH ONLY — NOT DEPLOYED. Synthetic probability model."""
from fractions import Fraction as F
from itertools import product, combinations
import unittest


def masses(p, t):
    by_weight = (1-3*p+3*p*p-t, p-2*p*p+t, p*p-t, t)
    return {bits: by_weight[sum(bits)] for bits in product((0, 1), repeat=3)}


class JointBoundsTests(unittest.TestCase):
    def test_sharp_endpoints(self):
        for q in range(2, 102):
            p = F(1, q)
            for t in (F(0), p**3, p**2):
                m = masses(p, t)
                self.assertEqual(sum(m.values()), 1)
                self.assertTrue(all(v >= 0 for v in m.values()))
                for i in range(3):
                    self.assertEqual(sum(v for b, v in m.items() if b[i]), p)
                for i, j in combinations(range(3), 2):
                    self.assertEqual(sum(v for b, v in m.items() if b[i] and b[j]), p*p)
                self.assertEqual(m[1, 1, 1], t)

    def test_outside_bounds_impossible(self):
        p = F(1, 101)
        for t in (-p**3, p*p+p**3):
            self.assertTrue(any(v < 0 for v in masses(p, t).values()))

    def test_independence_not_identified(self):
        p = F(1, 101)
        self.assertEqual(p*p/p**3, 101)
        self.assertEqual(masses(p, F(0))[1, 1, 1], 0)


if __name__ == '__main__':
    unittest.main()
