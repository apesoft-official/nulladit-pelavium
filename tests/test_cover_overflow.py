"""RESEARCH ONLY — NOT DEPLOYED. See NODSEL for production reference.
Synthetic one-window model: n independent background arrivals with p=1/2;
secret H is equally likely 0 or 1 and adds H messages. A fixed k-slot cover
schedule reveals no count if truly constant, but a visible overflow flag
(through retry or error behavior) leaks. This is not a model of real traffic.
Reference: https://arxiv.org/abs/2609.05119 (HTTP/2 fingerprinting preprint).
Candidate defensive gate: assess observable overflow, retry and backpressure
jointly with padding; no proposed changes to production scheduling or crypto.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import comb
import unittest


def optimal_guess(n, k, observe):
    if not 0 <= n <= 12 or k < 0:
        raise ValueError('outside finite experiment bounds')
    counts = [Counter(), Counter()]
    for bits in product((0, 1), repeat=n):
        for h in (0, 1):
            counts[h][observe(sum(bits)+h, k)] += 1
    keys = counts[0].keys() | counts[1].keys()
    return F(sum(max(counts[0][z], counts[1][z]) for z in keys), 2**(n+1))


class CoverOverflowTests(unittest.TestCase):
    def test_constant_schedule(self):
        for k in range(10):
            self.assertEqual(optimal_guess(8,k,lambda a,k:k), F(1,2))

    def test_overflow_formula(self):
        for n in range(9):
            for k in range(n+2):
                mass = F(comb(n,k),2**n) if k<=n else F(0)
                self.assertEqual(optimal_guess(n,k,lambda a,k:a>k), F(1,2)+mass/2)

    def test_peak_leak(self):
        self.assertEqual(optimal_guess(8,4,lambda a,k:a>k), F(163,256))

    def test_no_overflow_with_capacity(self):
        self.assertEqual(optimal_guess(8,9,lambda a,k:a>k), F(1,2))

    def test_invalid(self):
        for n,k in [(-1,0),(13,0),(0,-1)]:
            with self.assertRaises(ValueError):
                optimal_guess(n,k,lambda a,k:k)


if __name__ == '__main__':
    unittest.main()
