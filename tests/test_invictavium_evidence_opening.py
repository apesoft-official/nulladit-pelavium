"""RESEARCH ONLY — NOT DEPLOYED. Synthetic selective-opening counterexamples.
NODSEL: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
"""
from hashlib import sha256
from itertools import product
import unittest


# Deliberately tiny public test domain and entropy space; NOT a commitment API.
LABELS = (0, 1, 2, 3)
NONCES = range(16)


def digest(domain, label, nonce):
    return sha256(bytes((domain, label, nonce))).digest()


def matches(tag, domain, nonces):
    return {(label, nonce) for label, nonce in product(LABELS, nonces)
            if digest(domain, label, nonce) == tag}


class SelectiveOpeningTests(unittest.TestCase):
    def test_known_nonce_does_not_hide_small_label_set(self):
        for label, nonce in product(LABELS, NONCES):
            self.assertEqual(matches(digest(1, label, nonce), 1, (nonce,)),
                             {(label, nonce)})

    def test_small_hidden_nonce_space_is_not_sufficient(self):
        # At most 64 guesses for the entire toy domain, even with hidden nonce.
        for label, nonce in product(LABELS, NONCES):
            self.assertEqual(matches(digest(1, label, nonce), 1, NONCES),
                             {(label, nonce)})

    def test_domain_binding_does_not_prevent_shared_opening_leakage(self):
        # Knowing an opening in one domain makes a reused nonce known in another.
        for first, second, nonce in product(LABELS, LABELS, NONCES):
            self.assertNotEqual(digest(1, first, nonce), digest(2, second, nonce))
            self.assertEqual(matches(digest(2, second, nonce), 2, (nonce,)),
                             {(second, nonce)})

    def test_separate_nonce_does_not_follow_from_first_opening(self):
        # Independent uniform toy nonces: first opening leaves 16 possibilities.
        for first_nonce in NONCES:
            remaining = {(second, nonce) for second, nonce in product(LABELS, NONCES)}
            self.assertEqual(len(remaining), 64)
            self.assertEqual(sum(nonce == first_nonce for _, nonce in remaining), 4)

    def test_context_changes_are_detected_in_finite_fixture(self):
        tags = {digest(d, label, n) for d, label, n in product((1, 2, 3), LABELS, NONCES)}
        self.assertEqual(len(tags), 192)


if __name__ == '__main__':
    unittest.main()
