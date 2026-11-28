"""RESEARCH ONLY — NOT DEPLOYED.
Production provenance: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic

Synthetic Bayesian counterexample for VESTIGIUM. With probability c a
common Bernoulli(p) draw drives n alerts; otherwise each is independent.
Individual marginal rates remain p. P(all alerts) = c*p+(1-c)*p**n.
For n>=1 this is monotone in c, so assuming independent attacks and a
maximum benign common-cause weight gives a lower posterior bound within
this family only. No real traffic, identities, or evidence collected.
A posterior is not attribution, proof of intent, or lawful authority.
Require documented dependence assumptions and independent review; do
not automatically escalate, disclose, collect, or penalize on scores.
No production adoption without independent review and separate approval.
References:
https://doi.org/10.1145/357830.357849 (base-rate fallacy)
https://doi.org/10.3390/math14234321 (2026-11-24, false-alarm calibration)
https://doi.org/10.1103/bnrq-sp5w (2026-03-11, physical randomness
certification under stated assumptions; not evidence of alert independence).
Authenticity, independence and attribution are separate requirements.
This is not a new cryptographic primitive or a real prevalence estimate.
Run: python -m unittest discover -s tests -p test_correlated_evidence.py -v
"""
import unittest
from fractions import Fraction as F

def probability(x):
    x = F(x)
    if not 0 <= x <= 1:
        raise ValueError("probability outside [0,1]")
    return x

def all_alerts(p, common, count):
    p, common = probability(p), probability(common)
    if type(count) is not int or not 1 <= count <= 128:
        raise ValueError("positive bounded integer count required")
    return common*p + (1-common)*p**count

def posterior(prior, sensitivity, false_alarm, count, common_attack=0, common_benign=0):
    prior = probability(prior)
    a = prior*all_alerts(sensitivity, common_attack, count)
    b = (1-prior)*all_alerts(false_alarm, common_benign, count)
    if a+b == 0:
        raise ValueError("conditioning on impossible observation")
    return a/(a+b)

def lower_bound(prior, sensitivity, false_alarm, count, max_common_benign):
    return posterior(prior, sensitivity, false_alarm, count, 0, max_common_benign)

class CorrelatedEvidenceTests(unittest.TestCase):
    def test_one_alert_marginal(self):
        for c in range(11):
            self.assertEqual(all_alerts(F(1,100), F(c,10), 1), F(1,100))
    def test_independence(self):
        self.assertEqual(all_alerts(F(1,100),0,3), F(1,1000000))
    def test_common_cause(self):
        self.assertEqual(all_alerts(F(1,100),1,3), F(1,100))
    def test_false_alarm_floor(self):
        for n in range(1,20):
            self.assertGreaterEqual(all_alerts(F(1,100),F(1,10),n),F(1,1000))
    def test_posterior_counterexample(self):
        args=(F(1,1000),F(9,10),F(1,100),3)
        self.assertGreater(posterior(*args),F(99,100))
        self.assertLess(posterior(*args,common_benign=F(1,10)),F(1,2))
    def test_bound(self):
        args=(F(1,1000),F(9,10),F(1,100),3)
        low=lower_bound(*args,F(1,2))
        for a in range(11):
            for b in range(6):
                self.assertGreaterEqual(posterior(*args,F(a,10),F(b,10)),low)
    def test_impossible(self):
        with self.assertRaises(ValueError):
            posterior(F(1,2),0,0,1)
    def test_invalid(self):
        for args in ((-1,0,1),(1,2,1),(1,0,0),(1,0,True)):
            with self.assertRaises(ValueError):
                all_alerts(*args)
