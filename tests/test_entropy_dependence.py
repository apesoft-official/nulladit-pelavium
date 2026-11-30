"""RESEARCH ONLY - NOT DEPLOYED. Synthetic binary entropy-dependence model.
NODSEL: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
References: M. Sonmez Turan, E. Barker, J. Kelsey, K. McKay, M. Baish,
M. Boyle, Recommendation for the Entropy Sources Used for Random Bit
Generation, NIST SP 800-90B (2018), doi:10.6028/NIST.SP.800-90B.
G. Kossmann and R. Schwonnek, Reliable Entropy Estimation from Observed
Statistics for Device-Independent Quantum Cryptography, Quantum 10, 2238
(2026), doi:10.22331/q-2026-10-20-2238. The latter concerns conditional
von Neumann entropy; this experiment uses classical guessing probabilities,
not their quantum estimator. No external code was copied.
Model: X is fair, N independent Bernoulli(q), Y=X XOR N. A hypothetical
observer knows X. No physical entropy, actual users or production keys.
The XOR is a counterexample, not a recommended cryptographic combiner.
Legal baseline: docs/legal/weekly-2026-11-29.md; synthetic constants only,
no personal data, logging, interception or disclosure. Actual telemetry,
retention and custody questions under PIPEDA/BC PIPA and Criminal Code
s.184 require separate review; no changes to production or legal approval.
"""
from fractions import Fraction as F
from math import log2
import unittest


def joint(q):
    if not 0 <= q <= 1:
        raise ValueError('probability out of range')
    return {(x, x ^ n): F(1, 2) * (q if n else 1-q)
            for x in (0, 1) for n in (0, 1)}


def marginal(dist, axis):
    return {b: sum(p for pair, p in dist.items() if pair[axis] == b)
            for b in (0, 1)}


def guess_y_given_x(dist):
    return sum(max(dist[x, y] for y in (0, 1)) for x in (0, 1))


def xor_guess(dist):
    return max(sum(p for (x,y),p in dist.items() if x ^ y == b)
               for b in (0,1))


class EntropyDependenceTests(unittest.TestCase):
    def test_marginals_uniform(self):
        for k in range(101):
            d = joint(F(k,100))
            self.assertEqual(sum(d.values()), 1)
            for axis in (0,1):
                self.assertEqual(marginal(d,axis), {0:F(1,2),1:F(1,2)})

    def test_identical_and_complementary(self):
        for q in (F(0),F(1)):
            self.assertEqual(guess_y_given_x(joint(q)), 1)
            self.assertEqual(xor_guess(joint(q)), 1)

    def test_independent(self):
        self.assertEqual(guess_y_given_x(joint(F(1,2))), F(1,2))
        self.assertEqual(xor_guess(joint(F(1,2))), F(1,2))

    def test_closed_form(self):
        for k in range(101):
            q = F(k,100)
            expected = max(q,1-q)
            self.assertEqual(guess_y_given_x(joint(q)), expected)
            self.assertEqual(xor_guess(joint(q)), expected)
        self.assertAlmostEqual(-log2(float(xor_guess(joint(F(1,100))))),
                               0.014499569695115089)

    def test_invalid_probability(self):
        for q in (F(-1,10), F(11,10)):
            with self.assertRaises(ValueError):
                joint(q)


if __name__ == '__main__':
    unittest.main()
