import unittest
from fractions import Fraction as F
from experiments.conditional_entropy import guessing_probability as gp, correlated_bits, min_entropy

class ConditionalEntropyTests(unittest.TestCase):
    def test_balanced_marginals(self):
        for k in range(101):
            rows = correlated_bits(F(k,100))
            self.assertEqual(gp(rows, lambda x,y:x), F(1,2))
            self.assertEqual(gp(rows, lambda x,y:y), F(1,2))
    def test_xor_curve(self):
        for k in range(101):
            p = F(k,100)
            self.assertEqual(gp(correlated_bits(p), lambda x,y:x^y), max(p,1-p))
    def test_perfect_correlation(self):
        for p in (0,1):
            self.assertEqual(gp(correlated_bits(p),lambda x,y:x^y),1)
    def test_independent(self):
        self.assertEqual(gp(correlated_bits(F(1,2)),lambda x,y:x^y),F(1,2))
    def test_side_information(self):
        rows=correlated_bits(F(9,10),True)
        self.assertEqual(gp(rows,lambda x,y:x),1)
        self.assertEqual(gp(rows,lambda x,y:y),F(9,10))
        self.assertEqual(gp(rows,lambda x,y:(x,y)),F(9,10))
    def test_concatenation_not_additive(self):
        self.assertEqual(gp(correlated_bits(1),lambda x,y:(x,y)),F(1,2))
    def test_invalid(self):
        with self.assertRaises(ValueError):
            gp([(0,0,None,F(1,2))],lambda x,y:x)
        with self.assertRaises(ValueError):
            correlated_bits(2)
    def test_entropy(self):
        self.assertEqual(min_entropy(F(1,2)),1)
        self.assertEqual(min_entropy(F(1)),0)
        self.assertAlmostEqual(min_entropy(F(9,10)),0.1520030934)
