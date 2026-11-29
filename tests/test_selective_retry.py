"""RESEARCH ONLY — NOT DEPLOYED. Synthetic selective-retry bias model.

Adversary sees each fair binary outcome before deciding whether to accept.
Independent draws, at most n trials, no real traffic or cryptographic keys.
A fixed, precommitted draw avoids replacement bias in this model, but a
selective abort can still bias the conditional distribution of completed runs.
Not a randomness beacon, protocol implementation, or security proof.
NODSEL: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
Reference: NIST SP 800-90B (entropy validation is distinct from selection policy).
"""
from collections import Counter
from fractions import Fraction
from itertools import product
import unittest


def distribution(n, policy):
    if type(n) is not int or not 1 <= n <= 16:
        raise ValueError('bounded synthetic trial count required')
    counts = Counter(policy(bits) for bits in product((0, 1), repeat=n))
    return {k: Fraction(counts[k], 2**n) for k in (0, 1, None)}


class SelectiveRetryTests(unittest.TestCase):
    def test_fixed_draw(self):
        for n in range(1, 9):
            self.assertEqual(distribution(n, lambda b: b[0]),
                             {0: Fraction(1, 2), 1: Fraction(1, 2), None: 0})

    def test_retry_with_last_draw_fallback(self):
        for n in range(1, 9):
            d = distribution(n, lambda b: int(any(b)))
            self.assertEqual(d[1], 1 - Fraction(1, 2**n))
            self.assertEqual(d[None], 0)

    def test_abort_is_not_neutral(self):
        d = distribution(1, lambda b: 1 if b[0] else None)
        self.assertEqual(d[None], Fraction(1, 2))
        self.assertEqual(d[1] / (1 - d[None]), 1)

    def test_all_outcomes_counted(self):
        for n in range(1, 9):
            d = distribution(n, lambda b: 1 if any(b) else None)
            self.assertEqual(sum(d.values()), 1)
            self.assertEqual(d[None], Fraction(1, 2**n))

    def test_invalid_bounds(self):
        for n in (0, -1, 17, True, 2.5):
            with self.assertRaises(ValueError):
                distribution(n, lambda b: b[0])


if __name__ == '__main__':
    unittest.main()
