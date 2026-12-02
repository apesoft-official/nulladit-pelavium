"""Research only: exact probabilities for synthetic correlated indicators."""
from fractions import Fraction as F
from itertools import product
import unittest


def posterior(prior, sensitivity, false_positive, copies, shared):
    """All positive observations; shared=True means exact duplicate of one event."""
    if copies < 1:
        raise ValueError('positive observation count required')
    k = 1 if shared else copies
    a = prior * sensitivity ** k
    b = (1 - prior) * false_positive ** k
    if a + b == 0:
        raise ValueError('impossible observation')
    return a / (a + b)


class CorrelatedIndicatorTests(unittest.TestCase):
    def test_duplicate_does_not_raise_confidence(self):
        for k in range(1, 21):
            self.assertEqual(posterior(F(1,100),F(9,10),F(1,10),k,True), F(1,12))

    def test_independent_example(self):
        self.assertEqual(posterior(F(1,100),F(9,10),F(1,10),3,False), F(81,92))

    def test_uninformative_indicator(self):
        self.assertEqual(posterior(F(1,7),F(1,2),F(1,2),9,False),F(1,7))

    def test_exact_enumeration(self):
        for p,s,f,k in product([F(1,100),F(1,2),F(9,10)], [F(1,4),F(3,4)], [F(1,4),F(3,4)], range(1,6)):
            weights = [F(0), F(0)]
            for truth,prob in [(0,f),(1,s)]:
                for obs in product([0,1],repeat=k):
                    mass = (p if truth else 1-p)
                    for bit in obs:
                        mass *= prob if bit else 1-prob
                    if all(obs):
                        weights[truth] += mass
            self.assertEqual(posterior(p,s,f,k,False),weights[1]/sum(weights))

    def test_impossible_observation(self):
        with self.assertRaises(ValueError):
            posterior(F(1,2),F(0),F(0),2,True)
