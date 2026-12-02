"""RESEARCH ONLY — NOT DEPLOYED. Synthetic optional telemetry model.

Threat model: an observer sees independent, randomized reports of a fixed
synthetic binary attribute with equal prior probabilities. A report reveals
the true bit with probability p, otherwise its complement. The exact Bayes
guessing probability is half the sum of the maximum class likelihood over
all transcripts. The worst-case likelihood ratio for n reports is
(p/(1-p))**n. At p=3/4, one, three and five reports permit guessing with
probability 3/4, 27/32 and 459/512 respectively. These are original project
calculations applying established randomized response and privacy composition,
not a novel cipher, real-traffic measurement or system privacy guarantee.

PELAVIUM: optional, explicitly labelled statistical telemetry cannot be
evaluated in isolation; account for repeated disclosure and other observables.
VESTIGIUM: never randomize authenticated evidence, attribution, or actual
health/delivery status. No personal data or production instrumentation.
No deployment or on-chain changes; independent review required.
Production reference:
https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic

References (methods and related work; no source code copied):
[1] Stanley L. Warner, Randomized Response: A Survey Technique for Eliminating
    Evasive Answer Bias, Journal of the American Statistical Association,
    60(309), 63–69, March 1965. https://doi.org/10.1080/01621459.1965.10480775
    Source of randomized-response concept.
[2] Cynthia Dwork and Aaron Roth, The Algorithmic Foundations of Differential
    Privacy, Foundations and Trends in Theoretical Computer Science 9(3–4),
    2014. https://doi.org/10.1561/0400000042
    Background on privacy definitions and composition.
[3] Lennart Oldenburg, Marc Juarez, Enrique Argones Rúa and Claudia Diaz,
    MixMatch: Flow Matching for Mixnet Traffic, Proceedings on Privacy
    Enhancing Technologies 2024(2), 276–294.
    https://doi.org/10.56553/popets-2024-0050
    Related traffic correlation evidence, not a validation of this model.
"""
from fractions import Fraction as F
from itertools import product
from math import prod
import unittest


def transcript_probability(bits, secret, truth_probability):
    if secret not in (0, 1) or any(b not in (0, 1) for b in bits):
        raise ValueError('binary inputs required')
    if not F(1, 2) <= truth_probability < 1:
        raise ValueError('finite privacy ratio requires 1/2 <= p < 1')
    return prod((truth_probability if b == secret else 1-truth_probability for b in bits), start=F(1))


def guessing_probability(n, p):
    if n < 0:
        raise ValueError('negative transcript length')
    return sum((max(transcript_probability(t, 0, p), transcript_probability(t, 1, p)) for t in product((0, 1), repeat=n)), F(0))/2


class OptionalTelemetryPrivacyTests(unittest.TestCase):
    def test_one_release(self):
        self.assertEqual(guessing_probability(1, F(3,4)), F(3,4))

    def test_repeated_release(self):
        self.assertEqual(guessing_probability(3, F(3,4)), F(27,32))
        self.assertEqual(guessing_probability(5, F(3,4)), F(459,512))

    def test_likelihood_ratio_and_normalization(self):
        for n in range(1, 8):
            for p in (F(1,2), F(2,3), F(3,4), F(9,10)):
                rows = list(product((0,1), repeat=n))
                a = [transcript_probability(t,0,p) for t in rows]
                b = [transcript_probability(t,1,p) for t in rows]
                self.assertEqual(sum(a), 1)
                self.assertEqual(sum(b), 1)
                self.assertEqual(max(x/y for x,y in zip(a,b)), (p/(1-p))**n)

    def test_independent_fair_noise(self):
        for n in range(8):
            self.assertEqual(guessing_probability(n,F(1,2)), F(1,2))

    def test_invalid_inputs(self):
        for p in (F(0), F(1)):
            with self.assertRaises(ValueError):
                transcript_probability((0,),0,p)
        with self.assertRaises(ValueError):
            transcript_probability((2,),0,F(3,4))


if __name__ == '__main__':
    unittest.main()
