"""RESEARCH ONLY -- NOT DEPLOYED. Synthetic transcript candidate-set audit.

Production reference: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic

Hypothesis: a minimum anonymity-set size per observation is not a sufficient
transcript privacy criterion. Model: one fixed abstract candidate is always
included; each of two observations independently samples k-1 other candidates
uniformly without replacement from N-1 alternatives. Observer sees only sets,
not identities or real network traffic. This is a finite combinatorial model,
not a production observation model, cipher, or operational anonymity claim.

Defensive evaluation: compare per-observation and full-transcript candidate
coverage, and include dependence scenarios. Fixed sets are a contrasting model,
not a proposal to reuse keys, randomness or identifiable sets. For VESTIGIUM,
a small intersection is not attribution evidence; missing candidates may
reflect model error, incomplete evidence or innocent activity. Never publish
candidate lists, identities, or linkable evidence.

Reproduce: python -m unittest discover -s tests -p test_transcript_set_coverage.py -v
Background: https://doi.org/10.56553/popets-2025-0067 (distinct mix-network model).
"""
from fractions import Fraction
from itertools import combinations
from math import comb
import unittest


def _validate(n, k):
    if not (isinstance(n, int) and isinstance(k, int) and 1 <= k <= n):
        raise ValueError("require integer 1 <= k <= n")


def expected_two_round_overlap(n, k):
    """Expected total overlap, including the fixed abstract candidate."""
    _validate(n, k)
    if n == 1:
        return Fraction(1)
    return 1 + Fraction((k - 1) ** 2, n - 1)


def unique_overlap_probability(n, k):
    """Probability of a singleton overlap under independent uniform sampling."""
    _validate(n, k)
    if n - k < k - 1:
        return Fraction(0)
    return Fraction(comb(n - k, k - 1), comb(n - 1, k - 1))


class TranscriptCoverageTests(unittest.TestCase):
    def test_exact_small_universe(self):
        for n in range(2, 8):
            for k in range(1, n + 1):
                choices = [set(c) | {0} for c in combinations(range(1, n), k - 1)]
                overlaps = [len(a & b) for a in choices for b in choices]
                self.assertEqual(Fraction(sum(overlaps), len(overlaps)),
                                 expected_two_round_overlap(n, k))
                self.assertEqual(Fraction(overlaps.count(1), len(overlaps)),
                                 unique_overlap_probability(n, k))

    def test_sixteen_candidates(self):
        self.assertEqual(expected_two_round_overlap(16, 5), Fraction(31, 15))
        self.assertEqual(unique_overlap_probability(16, 5), Fraction(22, 91))

    def test_fixed_sets_are_distinct_model(self):
        fixed = {0, 1, 2, 3, 4}
        self.assertEqual(len(fixed & fixed), 5)
        self.assertNotEqual(len(fixed & fixed), expected_two_round_overlap(16, 5))

    def test_boundaries(self):
        self.assertEqual(expected_two_round_overlap(1, 1), 1)
        self.assertEqual(unique_overlap_probability(1, 1), 1)
        self.assertEqual(unique_overlap_probability(16, 16), 0)
        self.assertEqual(expected_two_round_overlap(16, 16), 16)

    def test_invalid_parameters(self):
        for args in [(0, 0), (3, 4), (3, 0), (3, 1.5)]:
            with self.assertRaises(ValueError):
                expected_two_round_overlap(*args)
            with self.assertRaises(ValueError):
                unique_overlap_probability(*args)


if __name__ == "__main__":
    unittest.main()
