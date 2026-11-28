"""RESEARCH ONLY — NOT DEPLOYED. Synthetic sparse recovery latency.
Production provenance: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic

Model: after a temporary compromise ends, a hypothetical authenticated fresh
key exchange needs k distinct erasure-coded chunks delivered within n fixed
slots. A stationary two-state Markov channel either delivers or drops each
chunk. This is a necessary delivery condition, NOT sufficient for healing:
authentication, secret entropy, peer synchronization, key deletion and
commitment to the transcript are assumed outside the model. No user traffic,
real keys, cryptographic implementation, or publication of evidence.
An observer may know all pre-recovery state; no ongoing endpoint compromise.
For VESTIGIUM, use the same model only for availability of padded batches,
not as evidence of actual incidents, identity, or confidentiality.
Compare independent and burst loss at identical stationary delivery rates.
References:
https://signal.org/docs/specifications/mlkembraid/
https://signal.org/docs/specifications/doubleratchet/
https://csrc.nist.gov/pubs/sp/800/227/final
https://arxiv.org/abs/2607.13816 (theoretical quantum resource estimates,
not evidence of a practical attack).
Run: python -m unittest discover -s tests -p test_sparse_healing_loss.py -v
Independent review and separate deployment approval required.
"""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import comb
import unittest


def distribution(slots, good_to_bad, bad_to_good):
    """Exact number of delivered chunks; channel initially stationary."""
    a, b = F(good_to_bad), F(bad_to_good)
    if type(slots) is not int or not 0 <= slots <= 128:
        raise ValueError("slots outside model bound")
    if not (0 <= a <= 1 and 0 <= b <= 1 and a+b > 0):
        raise ValueError("invalid or nonunique stationary channel")
    states = {(0, 0): a/(a+b), (1, 0): b/(a+b)}
    for _ in range(slots):
        out = defaultdict(F)
        for (good, count), p in states.items():
            to_good = 1-a if good else b
            out[1, count+good] += p*to_good
            out[0, count+good] += p*(1-to_good)
        states = out
    return tuple(sum((states.get((g, j), F(0)) for g in (0, 1)), F(0))
                 for j in range(slots+1))


def ready_probability(slots, required, a, b):
    if type(required) is not int or required < 1:
        raise ValueError("positive chunk threshold required")
    return sum(distribution(slots, a, b)[required:], F(0))


class SparseHealingLossTests(unittest.TestCase):
    def test_independent_matches_binomial(self):
        for n in range(1, 12):
            for p in (F(1, 10), F(1, 2), F(9, 10)):
                expected = tuple(comb(n,j)*p**j*(1-p)**(n-j)
                                 for j in range(n+1))
                self.assertEqual(distribution(n, 1-p, p), expected)

    def test_matches_exhaustive_path_enumeration(self):
        a,b = F(1,5),F(2,5)
        for n in range(1, 8):
            counts = [F(0)]*(n+1)
            for path in product((0,1), repeat=n):
                p = b/(a+b) if path[0] else a/(a+b)
                for previous,current in zip(path,path[1:]):
                    g = 1-a if previous else b
                    p *= g if current else 1-g
                counts[sum(path)] += p
            self.assertEqual(distribution(n,a,b), tuple(counts))

    def test_stationary_mean_and_mass(self):
        for a,b in ((F(1,10), F(9,10)), (F(1,50), F(9,50))):
            d = distribution(12,a,b)
            self.assertEqual(sum(d),1)
            self.assertEqual(sum(j*p for j,p in enumerate(d)),12*F(9,10))

    def test_correlated_loss_can_delay_recovery(self):
        independent = ready_probability(12,8,F(1,10),F(9,10))
        burst = ready_probability(12,8,F(1,50),F(9,50))
        self.assertLess(burst,independent)
        print(f"synthetic 12 slots / 8 chunks: independent={float(independent):.9f}, burst={float(burst):.9f}")

    def test_not_uniformly_worse(self):
        # Correlation also concentrates long good runs; never claim universal ordering.
        self.assertGreater(ready_probability(12,12,F(1,50),F(9,50)),
                           ready_probability(12,12,F(1,10),F(9,10)))

    def test_deadline_monotonic(self):
        a,b = F(1,50),F(9,50)
        seq = [ready_probability(n,8,a,b) for n in range(1,25)]
        self.assertEqual(seq, sorted(seq))

    def test_extremes_and_impossible_threshold(self):
        self.assertEqual(ready_probability(12,8,0,1),1)
        self.assertEqual(ready_probability(12,8,1,0),0)
        self.assertEqual(ready_probability(7,8,F(1,10),F(9,10)),0)

    def test_invalid_parameters(self):
        for args in ((-1,1,1),(129,1,1),(12,0,0),(12,-1,1),(12,1,2)):
            with self.assertRaises(ValueError):
                distribution(*args)
        with self.assertRaises(ValueError):
            ready_probability(12,0,1,1)


if __name__ == "__main__":
    unittest.main()
