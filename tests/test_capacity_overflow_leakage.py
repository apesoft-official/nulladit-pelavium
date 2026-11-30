"""RESEARCH ONLY — NOT DEPLOYED. Synthetic queue-overflow privacy model.
Production reference: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic

Threat model: passive observer of a publicly visible capacity/overflow flag;
no content, identities or cryptographic keys. Two equally likely workload
classes differ only in independent Bernoulli arrival probabilities over four
slots. The model does not describe measured NULLADIT traffic or guarantee
anonymity. A fixed envelope budget does not imply indistinguishable public
backpressure. Never hide necessary authenticated errors from recipients;
evaluate public and recipient-scoped signals separately. VESTIGIUM must not
interpret overload as intent or attribution. No production change proposed.

Related work: https://arxiv.org/abs/2608.04143 (structural/rhythmic leakage).
"""
from fractions import Fraction as F
from itertools import product
from math import comb
import unittest


def overflow(n, capacity, p):
    if n < 0 or not 0 <= capacity <= n or not 0 <= p <= 1:
        raise ValueError('invalid model parameters')
    return sum((comb(n,k)*p**k*(1-p)**(n-k) for k in range(capacity+1,n+1)), F(0))


def balanced_accuracy(a,b):
    return (1+abs(a-b))/2


def enumerate_overflow(n, capacity, p):
    return sum((p**sum(x)*(1-p)**(n-sum(x)) for x in product((0,1),repeat=n) if sum(x)>capacity), F(0))


class CapacityOverflowTests(unittest.TestCase):
    def test_exact_probabilities(self):
        self.assertEqual(overflow(4,2,F(1,4)),F(13,256))
        self.assertEqual(overflow(4,2,F(3,4)),F(189,256))
    def test_public_flag_leakage(self):
        self.assertEqual(balanced_accuracy(F(13,256),F(189,256)),F(27,32))
    def test_equal_public_distribution(self):
        self.assertEqual(balanced_accuracy(F(1,3),F(1,3)),F(1,2))
    def test_capacity_monotonicity_and_enumeration(self):
        for n in range(1,7):
            for p in (F(0),F(1,4),F(1,2),F(3,4),F(1)):
                previous=F(1)
                for c in range(n+1):
                    q=overflow(n,c,p)
                    self.assertEqual(q,enumerate_overflow(n,c,p))
                    self.assertLessEqual(q,previous)
                    previous=q
    def test_invalid_parameters(self):
        for args in ((4,5,F(1,2)),(4,2,F(5,4)),(-1,0,F(0))):
            with self.assertRaises(ValueError): overflow(*args)


if __name__=='__main__': unittest.main()
