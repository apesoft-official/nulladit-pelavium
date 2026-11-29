"""RESEARCH ONLY — NOT DEPLOYED. A finite shared-entropy counterexample.

References: NIST SP 800-227 https://doi.org/10.6028/NIST.SP.800-227;
https://arxiv.org/abs/2609.21273 (transcript binding, preprint).
Adversary observes a public variable Z and guesses X xor Y. Synthetic equal-
weight samples only. Uniform marginals do not imply independent components.
Candidate research gate: separately assess shared failure domains and entropy
conditional on observable side information, in addition to authenticated
transcripts and standardized KEM-combiner review. XOR is a deliberately weak
illustrative construction, NOT a proposed replacement for an approved KDF.
No claim about actual ML-KEM, NULLADIT randomness, or quantum security.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
import unittest


def guessing_probability(samples):
    groups = defaultdict(Counter)
    n = 0
    for x, y, z in samples:
        groups[z][x ^ y] += 1
        n += 1
    if n == 0:
        raise ValueError('empty sample space')
    return F(sum(max(counts.values()) for counts in groups.values()), n)


class HybridEntropyDependenceTests(unittest.TestCase):
    def test_independent_uniform(self):
        for width in range(1, 7):
            m = 1 << width
            self.assertEqual(guessing_probability((x,y,0) for x in range(m) for y in range(m)), F(1,m))

    def test_shared_source_uniform_marginals(self):
        for width in range(1, 7):
            m = 1 << width
            samples = [(x,x,0) for x in range(m)]
            for i in (0,1):
                self.assertEqual(Counter(t[i] for t in samples), Counter(range(m)))
            self.assertEqual(guessing_probability(samples), 1)

    def test_public_correlation(self):
        for width in range(1, 7):
            m = 1 << width
            # Even unconditionally independent X,Y can have public side information.
            self.assertEqual(guessing_probability((x,y,x^y) for x in range(m) for y in range(m)), 1)

    def test_partial_leakage(self):
        for width in range(1, 7):
            m = 1 << width
            for disclosed in range(width+1):
                mask = (1 << disclosed)-1
                samples = ((x,y,(x^y)&mask) for x in range(m) for y in range(m))
                self.assertEqual(guessing_probability(samples), F(1,1 << (width-disclosed)))

    def test_empty(self):
        with self.assertRaises(ValueError):
            guessing_probability([])


if __name__ == '__main__':
    unittest.main()
