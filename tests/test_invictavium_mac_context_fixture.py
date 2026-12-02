"""RESEARCH ONLY: synthetic MAC model, not wallet or PQ signature code."""
import hashlib
import hmac
import json
import unittest

WALLET = b'public-test-fixture-wallet'
IDENTITY = b'public-test-fixture-identity'
ROTATED = b'public-test-fixture-rotated'
BASE = ('messaging', 324, 2, 'hybrid-required', 'login', 'nonce-1')


def tag(key, context):
    return hmac.digest(key, json.dumps(context, separators=(',', ':')).encode(), 'sha256')


def accept(context, expected, wallet_proof, identity_proof, identity_key):
    return (context == expected and
            hmac.compare_digest(wallet_proof, tag(WALLET, context)) and
            hmac.compare_digest(identity_proof, tag(identity_key, context)))


class ContextBindingTests(unittest.TestCase):
    def test_valid(self):
        self.assertTrue(accept(BASE, BASE, tag(WALLET, BASE), tag(IDENTITY, BASE), IDENTITY))

    def test_wallet_only(self):
        self.assertFalse(accept(BASE, BASE, tag(WALLET, BASE), tag(WALLET, BASE), IDENTITY))

    def test_context_replay(self):
        for i, replacement in enumerate(('other-app', 1, 1, 'classical-only', 'recover', 'nonce-2')):
            changed = BASE[:i] + (replacement,) + BASE[i+1:]
            # Even a fresh wallet proof does not authorize reuse of the old independent proof.
            self.assertFalse(accept(changed, changed, tag(WALLET, changed), tag(IDENTITY, BASE), IDENTITY))
            self.assertFalse(accept(changed, BASE, tag(WALLET, changed), tag(IDENTITY, changed), IDENTITY))

    def test_rotation(self):
        self.assertFalse(accept(BASE, BASE, tag(WALLET, BASE), tag(IDENTITY, BASE), ROTATED))
        self.assertTrue(accept(BASE, BASE, tag(WALLET, BASE), tag(ROTATED, BASE), ROTATED))

    def test_recovery_and_replay_limit(self):
        # Negative result: binding cannot repair rollback of trusted state or consume a nonce.
        proof = tag(IDENTITY, BASE)
        wallet = tag(WALLET, BASE)
        self.assertTrue(accept(BASE, BASE, wallet, proof, IDENTITY))
        self.assertTrue(accept(BASE, BASE, wallet, proof, IDENTITY))
        self.assertFalse(accept(BASE, BASE, wallet, proof, ROTATED))
