"""PELAVIUM research only; synthetic model, not deployed.

Hypothesis: equal marginal distributions of two public observations do not
imply equal joint distributions. For an equally likely hidden binary class,
choose X uniformly and set Y = X xor C xor E, with independent binary noise
E of probability q. X and Y separately disclose nothing; the pair discloses
class information when q != 1/2. This is a toy model, not a production attack.
Defensive candidate: validate joint distributions of authorized synthetic
traces rather than only per-feature balance. Do not collect real traffic,
change honest status signals, or treat correlation as individual attribution.

Reference: Guangjie Liu, Guang Chen, Weiwei Liu, The Inevitability of
Side-Channel Leakage in Encrypted Traffic, arXiv preprint, 15 Feb 2026,
https://arxiv.org/abs/2602.14055. The paper motivates examining observable
protocol distributions; this binary model and exact tests are project work,
not a reproduction or proof of the paper's theorem. No copied code.
Legal boundary: docs/legal/weekly-2026-11-29.md; synthetic constants only,
no interception, metadata collection, retention, disclosure or personal data.
Any real trace experiment requires a separate necessity, custody, access,
retention and Canadian legal review (PIPEDA, BC PIPA, Criminal Code s.184).
"""
from fractions import Fraction as F
from itertools import product
import unittest


def distribution(c, q):
    if c not in (0, 1) or not 0 <= q <= 1:
        raise ValueError('invalid synthetic model parameter')
    return {(x, y): (1-q if y == x ^ c else q)/2
            for x, y in product((0, 1), repeat=2)}


def marginal(d, index):
    return {v: sum(p for xy, p in d.items() if xy[index] == v)
            for v in (0, 1)}


def bayes_success(a, b):
    return sum(max(a[k], b[k]) for k in a)/2


class JointObservationTests(unittest.TestCase):
    def test_equal_marginals(self):
        for i in range(101):
            q = F(i, 100)
            for c, index in product((0, 1), repeat=2):
                self.assertEqual(marginal(distribution(c,q),index),{0:F(1,2),1:F(1,2)})

    def test_joint_guessing(self):
        for i in range(101):
            q = F(i,100)
            a,b = distribution(0,q),distribution(1,q)
            self.assertEqual(sum(a.values()),1)
            self.assertEqual(sum(b.values()),1)
            self.assertEqual(bayes_success(a,b),max(q,1-q))

    def test_each_feature_alone(self):
        for i in range(101):
            q=F(i,100)
            for k in (0,1):
                self.assertEqual(bayes_success(marginal(distribution(0,q),k),marginal(distribution(1,q),k)),F(1,2))

    def test_equal_joint_distributions(self):
        self.assertEqual(distribution(0,F(1,2)),distribution(1,F(1,2)))

    def test_invalid_parameters(self):
        for c,q in ((2,F(1,2)),(0,F(-1)),(1,F(2))):
            with self.assertRaises(ValueError):
                distribution(c,q)


if __name__ == '__main__':
    unittest.main()
