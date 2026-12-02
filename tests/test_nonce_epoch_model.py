"""RESEARCH ONLY - NOT DEPLOYED. Synthetic nonce lifecycle model.
NODSEL: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
References:
Morris Dworkin, Recommendation for Block Cipher Modes of Operation:
Galois/Counter Mode (GCM) and GMAC, NIST SP 800-38D (2007),
https://doi.org/10.6028/NIST.SP.800-38D (same-key IV uniqueness).
Muhammad Asfand Hafeez, Zain Ul Abideen, Amna Zafar, Kazi Hassan Shakib,
Arslan Munir, APQKE-DR: Entropy-Failure Analysis of a Post-Quantum-Initialized
Ratcheted Channel, arXiv preprint, 24 November 2026,
https://arxiv.org/abs/2611.32024 (motivation: entropy-path failures).
This project-authored toy model checks elementary occupancy probabilities
and simulated snapshot rollback; it does not implement the paper, a cipher,
or a production nonce allocator. No copied code.
Adversary model: state can accidentally roll back; no live keys, messages,
or network activity. A key epoch represents actual distinct key material,
not a resettable label. Nonce uniqueness is required per key; a fresh epoch
label alone cannot prove fresh keys. A candidate lifecycle invariant is
to refuse encryption after uncertain state restoration until reviewed
fresh-key establishment completes. Independent review required.
VESTIGIUM: synthetic duplicate pairs are not evidence of malicious intent.
Legal baseline: AGENTS.md and docs/legal/weekly-2026-11-29.md reviewed.
No personal data, collection, interception, retention or disclosure;
actual diagnostic fields and custody/retention require Canadian counsel
review under applicable PIPEDA/BC PIPA and Criminal Code s.184.
No production deployment, contract changes or legal approval.
"""
from fractions import Fraction
from itertools import product
import unittest


def collision_probability(draws, space):
    if space < 1 or draws < 0:
        raise ValueError('invalid parameters')
    if draws > space:
        return Fraction(1)
    survival = Fraction(1)
    for i in range(draws):
        survival *= Fraction(space-i, space)
    return 1-survival


def reuse_pairs(events):
    seen, duplicates = set(), 0
    for key_epoch, nonce in events:
        pair = (key_epoch, nonce)
        duplicates += pair in seen
        seen.add(pair)
    return duplicates


class NonceEpochTests(unittest.TestCase):
    def test_exhaustive(self):
        for space in range(1, 7):
            for draws in range(5):
                bad = sum(len(set(xs)) < draws for xs in product(range(space), repeat=draws))
                self.assertEqual(collision_probability(draws,space), Fraction(bad,space**draws))

    def test_restored_state(self):
        first = [(0,i) for i in range(4)]
        self.assertEqual(reuse_pairs(first+first), 4)

    def test_distinct_key_epoch(self):
        self.assertEqual(reuse_pairs([(e,i) for e in range(2) for i in range(4)]),0)

    def test_epoch_label_not_key_proof(self):
        # Model labels must identify actual distinct keys, not merely counters.
        self.assertEqual(reuse_pairs([(0,0),(0,0)]),1)

    def test_invalid(self):
        for args in ((-1,4),(2,0)):
            with self.assertRaises(ValueError):
                collision_probability(*args)

if __name__ == '__main__':
    unittest.main()
