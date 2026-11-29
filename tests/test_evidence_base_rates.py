"""RESEARCH ONLY - NOT DEPLOYED. Synthetic evidence uncertainty model.

No personal data, attribution, or operational scoring. A positive test is
not proof of misconduct. Conditional independence must not be assumed.
Compare https://arxiv.org/abs/2611.12442 and https://arxiv.org/abs/2610.05766
for observability and conditional uncertainty, not as validation of this model.
Production reference: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
"""
from fractions import Fraction as F
import unittest


def posterior(prior, sensitivity, false_positive):
    if any(not isinstance(x, F) or not 0 <= x <= 1
           for x in (prior, sensitivity, false_positive)):
        raise ValueError('require rational probabilities in [0,1]')
    true = prior * sensitivity
    total = true + (1-prior) * false_positive
    if total == 0:
        raise ValueError('conditioning event impossible')
    return true / total


def joint_bounds(a, b):
    return max(F(0), a+b-1), min(a,b)


class EvidenceBaseRateTests(unittest.TestCase):
    def test_rare_event(self):
        self.assertEqual(posterior(F(1,1000), F(99,100), F(1,100)), F(11,122))

    def test_copied_signal(self):
        p, t, f = F(1,1000), F(99,100), F(1,100)
        self.assertEqual(posterior(p,t,f), posterior(p,min(t,t),min(f,f)))
        self.assertGreater(posterior(p,t*t,f*f), F(9,10))

    def test_unknown_dependence(self):
        p, t, f = F(1,1000), F(99,100), F(1,100)
        tlo, thi = joint_bounds(t,t)
        flo, fhi = joint_bounds(f,f)
        self.assertEqual(posterior(p,tlo,fhi), F(98,1097))
        self.assertEqual(posterior(p,thi,flo), 1)

    def test_uninformative(self):
        for i in range(1,100):
            p=F(i,100)
            self.assertEqual(posterior(p,F(1,2),F(1,2)),p)

    def test_impossible(self):
        with self.assertRaises(ValueError):
            posterior(F(1,2),F(0),F(0))

    def test_invalid(self):
        for bad in (F(-1),F(2),0.5):
            with self.assertRaises(ValueError):
                posterior(bad,F(1),F(0))

if __name__ == '__main__':
    unittest.main()
