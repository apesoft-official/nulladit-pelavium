"""Synthetic joint-observation counterexample; no production data or crypto."""
from collections import Counter
from fractions import Fraction
import unittest


def distributions(bits, mask, projection):
    return [Counter(projection(m, m ^ secret) for m in mask) for secret in bits]


def tv(a, b):
    return sum(abs(Fraction(a[k], sum(a.values())) -
                   Fraction(b[k], sum(b.values()))) for k in a.keys() | b.keys()) / 2


class JointLeakage(unittest.TestCase):
    def test_first_marginal(self):
        self.assertEqual(tv(*distributions([0, 1], [0, 1], lambda a,b:a)), 0)

    def test_second_marginal(self):
        self.assertEqual(tv(*distributions([0, 1], [0, 1], lambda a,b:b)), 0)

    def test_joint_distinguishes_perfectly(self):
        self.assertEqual(tv(*distributions([0, 1], [0, 1], lambda a,b:(a,b))), 1)

    def test_independent_dummy_observation(self):
        a = Counter((m, n) for m in [0, 1] for n in [0, 1])
        self.assertEqual(tv(a, a), 0)

    def test_exhaustive_mask_bias(self):
        for n in range(1, 65):
            for k in range(n+1):
                mask = [0]*k + [1]*(n-k)
                self.assertEqual(tv(*distributions([0,1], mask, lambda a,b:b)), abs(Fraction(2*k-n,n)))
                self.assertEqual(tv(*distributions([0,1], mask, lambda a,b:(a,b))), 1)

if __name__ == '__main__':
    unittest.main()
