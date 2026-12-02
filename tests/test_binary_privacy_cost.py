"""RESEARCH ONLY — NOT DEPLOYED. Synthetic binary-observation cost bound.

Fair secret label X, binary observed Y, error cost d=P(X!=Y).
H(X|Y)=H(X xor Y|Y)<=H(X xor Y)=h2(d), so I>=1-h2(d).
A binary symmetric channel achieves equality. For a budget D<=1/2,
I>=1-h2(D). This is not a cover-traffic fraction, operational anonymity,
new encryption primitive, or recommendation to randomize evidence.
See https://arxiv.org/abs/2607.17889 for broader rate-distortion research.
"""
import math
import unittest


def h2(p):
    if not 0 <= p <= 1:
        raise ValueError('probability outside [0,1]')
    return -sum(x * math.log2(x) for x in (p, 1-p) if x)


def channel(a, b):
    # a=P(Y=1|X=0), b=P(Y=0|X=1), equal prior
    if not (0 <= a <= 1 and 0 <= b <= 1):
        raise ValueError('invalid transition probability')
    d = (a+b)/2
    info = h2((1+a-b)/2) - (h2(a)+h2(b))/2
    return d, info


class BinaryPrivacyCostTests(unittest.TestCase):
    def test_symmetric_attains_bound(self):
        for k in range(51):
            p=k/100
            d, info=channel(p,p)
            self.assertAlmostEqual(info,1-h2(d),places=12)

    def test_finite_grid_lower_bound(self):
        for i in range(101):
            for j in range(101):
                d, info=channel(i/100,j/100)
                self.assertGreaterEqual(info+1e-12,1-h2(d))

    def test_quarter_flip_not_zero_leakage(self):
        self.assertAlmostEqual(channel(.25,.25)[1],.18872187554086717)

    def test_same_cost_different_leakage(self):
        d, info=channel(.5,0)
        self.assertEqual(d,.25)
        self.assertGreater(info,channel(.25,.25)[1])

    def test_endpoints_and_negative_controls(self):
        self.assertEqual(channel(0,0),(0,1))
        self.assertEqual(channel(.5,.5),(.5,0))
        self.assertEqual(channel(1,1),(1,1))
        with self.assertRaises(ValueError): channel(-.1,.5)
        with self.assertRaises(ValueError): h2(1.1)


if __name__=='__main__': unittest.main()
