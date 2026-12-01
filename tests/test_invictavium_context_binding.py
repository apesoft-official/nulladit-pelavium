"""Research-only symbolic authorization context model; no signatures or real identities."""
from itertools import product
from dataclasses import dataclass, replace
import unittest

@dataclass(frozen=True)
class Record:
    authority: str = "independent"
    domain: str = "network-A"
    purpose: str = "rotate"
    suite: str = "hybrid"
    challenge: str = "fresh"
    predecessor: str = "root-A"
    epoch: int = 3

EXPECTED = Record()
ALTERNATIVES = dict(authority="wallet-only", domain="network-B", purpose="login",
                    suite="classical", challenge="old", predecessor="root-B", epoch=2)

def eligible(record, expected):
    # Model only records whose authenticity has already been established.
    # Equality represents a required context check, not a cryptographic verifier.
    return record == expected

def legacy(record, expected):
    return record.epoch >= expected.epoch

class ContextBindingTests(unittest.TestCase):
    def test_exhaustive_context_combinations(self):
        accepted = weak = 0
        for bits in product((False, True), repeat=len(ALTERNATIVES)):
            changed = {field: value for (field, value), bit in zip(ALTERNATIVES.items(), bits) if bit}
            candidate = replace(EXPECTED, **changed)
            accepted += eligible(candidate, EXPECTED)
            weak += legacy(candidate, EXPECTED)
            self.assertEqual(eligible(candidate, EXPECTED), not any(bits))
        self.assertEqual((accepted, weak), (1, 64))

    def test_independent_recovery_is_not_wallet_login(self):
        for field, value in ALTERNATIVES.items():
            with self.subTest(field=field):
                self.assertFalse(eligible(replace(EXPECTED, **{field: value}), EXPECTED))
        self.assertFalse(eligible(replace(EXPECTED, epoch=4), EXPECTED))
        self.assertTrue(eligible(EXPECTED, EXPECTED))

    def test_compromised_verifier_anchor_is_outside_model(self):
        forged_context = replace(EXPECTED, authority="wallet-only", predecessor="root-B")
        self.assertFalse(eligible(forged_context, EXPECTED))
        # If an attacker controls the expected state, matching fields cannot save it.
        self.assertTrue(eligible(forged_context, forged_context))

if __name__ == "__main__":
    unittest.main()
