"""RESEARCH ONLY — NOT DEPLOYED. Synthetic binary observability model.

Production reference: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
A uniform secret S, uniform independent mask R and independent noise N
with P(N=1)=q produce A=R and B=S xor R xor N. Each marginal hides S;
the pair permits optimal guessing with max(q,1-q). Separate channels
are NOT independent conditional on S. No claim about deployed traffic.
Candidate defensive gate: evaluate joined observables and mask reuse,
not just per-channel scores. This is not encryption or a traffic defense.
References: https://arxiv.org/abs/2605.31277 and
https://arxiv.org/abs/2609.05119 (traffic metadata and evaluation).
Independent review required before any production adoption.
"""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
import unittest


def guess(rows):
    """Optimal binary guessing from exact joint probability rows (s, obs, p)."""
    masses = defaultdict(lambda: [F(0), F(0)])
    for s, obs, p in rows:
        masses[obs][s] += p
    return sum(map(max, masses.values()), F(0))


def channel(q, observation):
    if not 0 <= q <= 1:
        raise ValueError("noise must be a probability")
    return [(s, observation(r, s ^ r ^ n), (q if n else 1-q)/4)
            for s, r, n in product(range(2), repeat=3)]


class JointObservabilityTests(unittest.TestCase):
    def test_marginals(self):
        for q in (F(0), F(1, 4), F(1, 2), F(1)):
            self.assertEqual(guess(channel(q, lambda a,b: a)), F(1, 2))
            self.assertEqual(guess(channel(q, lambda a,b: b)), F(1, 2))

    def test_joined_exact(self):
        for i in range(17):
            q = F(i, 16)
            self.assertEqual(guess(channel(q, lambda a,b: (a,b))), max(q, 1-q))

    def test_probability_mass(self):
        self.assertEqual(sum(p for _,_,p in channel(F(1, 4), tuple_pair)), 1)

    def test_invalid_noise(self):
        for q in (F(-1, 4), F(5, 4)):
            with self.assertRaises(ValueError):
                channel(q, tuple_pair)

    def test_mask_reuse_exposes_relation(self):
        reused, fresh = [], []
        for s,t,r,u in product(range(2), repeat=4):
            reused.append((s ^ t, (s ^ r, t ^ r), F(1,16)))
            fresh.append((s ^ t, (s ^ r, t ^ u), F(1,16)))
        self.assertEqual(guess(reused), 1)
        self.assertEqual(guess(fresh), F(1,2))


def tuple_pair(a,b):
    return a,b


if __name__ == '__main__':
    unittest.main()
