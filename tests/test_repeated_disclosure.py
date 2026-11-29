"""RESEARCH ONLY — NOT DEPLOYED. Synthetic binary telemetry model.

Threat: a passive observer links n reports of the same uniform secret bit.
Each report equals the bit with probability p; fresh reports are independent
conditional on the bit. A memoized report is a single draw repeated verbatim.
Equal-prior optimal success = (1 + total variation)/2. This is not a protocol
or a recommendation to publish stable identifiers; memoization creates links.
Compare against composition in https://www.cis.upenn.edu/~aaroth/Papers/privacybook.pdf
Context: https://arxiv.org/abs/2611.12442 and https://arxiv.org/abs/2610.05766
No production data, encryption replacement, or quantum-security claim.
"""
from fractions import Fraction as F
from math import comb
import unittest


def success(n, p, memoized=False):
    if type(n) is not int or n < 1 or not isinstance(p, F) or not F(1, 2) <= p <= 1:
        raise ValueError('require positive integer n and rational p in [1/2, 1]')
    if memoized:
        return p
    q = 1 - p
    return sum(max(comb(n,k)*p**k*q**(n-k), comb(n,k)*q**k*p**(n-k))
               for k in range(n+1)) / 2


class RepeatedDisclosureTests(unittest.TestCase):
    def test_single(self):
        self.assertEqual(success(1,F(3,4)), F(3,4))
    def test_three(self):
        self.assertEqual(success(3,F(3,4)), F(27,32))
    def test_unbiased(self):
        for n in range(1,33):
            self.assertEqual(success(n,F(1,2)), F(1,2))
    def test_monotonic(self):
        for p in [F(1,2),F(2,3),F(3,4),F(9,10),F(1)]:
            values=[success(n,p) for n in range(1,33)]
            self.assertEqual(values,sorted(values))
    def test_memoized(self):
        for n in range(1,33):
            self.assertEqual(success(n,F(3,4),True),F(3,4))
    def test_invalid(self):
        for n,p in [(0,F(3,4)),(True,F(3,4)),(1,F(1,3)),(1,F(5,4)),(1,.75)]:
            with self.assertRaises(ValueError):
                success(n,p)


if __name__ == '__main__':
    unittest.main()
