"""RESEARCH ONLY — synthetic joint-observation counterexample, not a transport.
See research/invictavium/2026-12-03/0600.md for attribution and assumptions.
"""
from collections import Counter
from itertools import product
from math import log2
import unittest

def mi(rows):
    joint = Counter(rows)
    px = Counter(x for x, _ in rows)
    py = Counter(y for _, y in rows)
    n = len(rows)
    return sum(c/n * log2(c*n/(px[x]*py[y])) for (x,y),c in joint.items())

class JointMetadataTests(unittest.TestCase):
    def setUp(self):
        self.rows = [(x, m, x ^ m) for x,m in product(range(2), repeat=2)]
    def test_each_marginal_independent(self):
        for i in (1,2):
            self.assertAlmostEqual(mi([(r[0],r[i]) for r in self.rows]),0)
    def test_joint_reveals_bit(self):
        self.assertAlmostEqual(mi([(x,(a,b)) for x,a,b in self.rows]),1)
    def test_independent_joint_cover(self):
        rows = [(x,(a,b)) for x,a,b in product(range(2), repeat=3)]
        self.assertAlmostEqual(mi(rows),0)
    def test_joint_noise_reduces_leakage(self):
        # Four equally likely noise states, one flips the observable.
        rows = [(x,(m,x^m^int(k==0))) for x,m,k in product(range(2),range(2),range(4))]
        h = -0.25*log2(0.25)-0.75*log2(0.75)
        self.assertAlmostEqual(mi(rows),1-h)
