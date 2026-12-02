"""RESEARCH ONLY -- NOT DEPLOYED. Production reference: NODSEL.
https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic

Synthetic joint-observation counterexample, not a cryptographic primitive.
Secret hypothesis H is 0 or 1 with equal priors. Observer sees two public
channels. Let R be a uniform k-bit mask; shared-randomness model emits
(R, R XOR H). Each marginal is invariant to H, but the joint supports are
disjoint. With independent uniform masks the joint distributions are equal.
The latter is a control, not a proposed protocol; real channels may be
correlated by shared scheduling, retries, entropy, hardware or state.

For VESTIGIUM, examine joint disclosure of epochs, evidence publication
schedules and other metadata even if each channel separately looks private.
For PELAVIUM, evaluate joint timing/packet/physical traces rather than
individual averages or marginal distributions. Do not collect real user data.
No production leakage, security proof, binding, authentication or quantum
security follows from this finite model. No scheme should be deployed.

Research context: Gunasekara et al., GETA, 29 May 2026 (metadata-only
classification), https://arxiv.org/abs/2605.31277.
Rubboli and Tomamichel, 27 Jan 2026 (composable extraction against quantum
side information), https://arxiv.org/abs/2601.19182.
NIST SP 800-227 addresses standardized KEM use, not metadata anonymity:
https://doi.org/10.6028/NIST.SP.800-227.
Run: python -m unittest discover -s tests -p test_joint_observation_privacy.py -v
"""
from collections import Counter
from fractions import Fraction
from itertools import product
import unittest


def observations(bits, hypothesis, shared):
    if type(bits) is not int or not 1 <= bits <= 8:
        raise ValueError("synthetic model limits mask width to 1..8 bits")
    if type(hypothesis) is not int or hypothesis not in (0, 1):
        raise ValueError("invalid hypothesis")
    if type(shared) is not bool:
        raise ValueError("invalid mask policy")
    masks = range(1 << bits)
    if shared:
        return [(r, r ^ hypothesis) for r in masks]
    return [(r, s ^ hypothesis) for r, s in product(masks, repeat=2)]


def tv(left, right):
    """Exact finite-distribution total variation distance."""
    a, b = Counter(left), Counter(right)
    n, m = sum(a.values()), sum(b.values())
    if not n or not m:
        raise ValueError("empty observation distribution")
    return sum(abs(Fraction(a[x], n) - Fraction(b[x], m))
               for x in a.keys() | b.keys()) / 2


def success(left, right):
    return (1 + tv(left, right)) / 2


class JointObservationPrivacyTests(unittest.TestCase):
    def test_each_marginal_is_invariant(self):
        for bits in range(1, 9):
            a, b = observations(bits, 0, True), observations(bits, 1, True)
            for index in (0, 1):
                self.assertEqual(tv([x[index] for x in a],
                                    [x[index] for x in b]), 0)

    def test_shared_mask_joint_leakage(self):
        for bits in range(1, 9):
            self.assertEqual(success(observations(bits, 0, True),
                                     observations(bits, 1, True)), 1)

    def test_independent_control(self):
        for bits in range(1, 9):
            self.assertEqual(success(observations(bits, 0, False),
                                     observations(bits, 1, False)), Fraction(1, 2))

    def test_shared_mask_not_fixed_by_increasing_width(self):
        self.assertEqual(success(observations(1, 0, True),
                                 observations(1, 1, True)),
                         success(observations(8, 0, True),
                                 observations(8, 1, True)))

    def test_partial_overlap(self):
        self.assertEqual(success([0, 0, 1, 1], [0, 0, 0, 0]), Fraction(3, 4))

    def test_invalid_inputs(self):
        for args in [(0, 0, True), (9, 0, True), (True, 0, True),
                     (1, True, True), (1, 2, True), (1, 0, 1)]:
            with self.assertRaises(ValueError):
                observations(*args)
        with self.assertRaises(ValueError):
            tv([], [1])


if __name__ == "__main__":
    unittest.main()
