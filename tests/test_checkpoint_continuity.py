"""RESEARCH ONLY — NOT DEPLOYED. Synthetic continuity model, not a protocol.
An independently retained, authenticated checkpoint must not be rolled back
with local state. A read-only exact checkpoint comparison deliberately blocks
both stale and ahead states; recovery requires a separate reviewed protocol.
No real identifiers or messages; hashes are symbolic synthetic state digests.
References: https://www.rfc-editor.org/rfc/rfc9420.html (epoch/transcript state),
https://arxiv.org/abs/2611.32024 (entropy assumptions, preprint).
Threat model: local snapshot restoration, conflicting state, unavailable witness;
not a proof against compromised witnesses, key theft, or simultaneous rollback.
"""
import hashlib
import unittest
from dataclasses import dataclass

@dataclass(frozen=True)
class Checkpoint:
    epoch: int
    digest: bytes


def sample(epoch, label):
    return Checkpoint(epoch, hashlib.sha256(label.encode()).digest())


def eligible(local, trusted):
    # `trusted` is already authenticated and independently current by assumption.
    if not isinstance(local, Checkpoint) or not isinstance(trusted, Checkpoint):
        return False
    return (type(local.epoch) is int and type(trusted.epoch) is int
            and local.epoch >= 0 and local.epoch == trusted.epoch
            and type(local.digest) is bytes and type(trusted.digest) is bytes
            and len(local.digest) == len(trusted.digest) == 32
            and local.digest == trusted.digest)


class CheckpointContinuity(unittest.TestCase):
    def setUp(self):
        self.latest = sample(2, 'synthetic-state-2')

    def test_exact_checkpoint(self):
        self.assertTrue(eligible(self.latest, self.latest))

    def test_old_snapshot(self):
        self.assertFalse(eligible(sample(1, 'synthetic-state-1'), self.latest))

    def test_equal_epoch_conflict(self):
        self.assertFalse(eligible(sample(2, 'synthetic-conflict'), self.latest))

    def test_ahead_state_requires_recovery(self):
        self.assertFalse(eligible(sample(3, 'synthetic-state-3'), self.latest))

    def test_unavailable_checkpoint(self):
        self.assertFalse(eligible(self.latest, None))

    def test_malformed_state(self):
        for invalid in (Checkpoint(-1, b'x'*32), Checkpoint(True, b'x'*32),
                        Checkpoint(2, b'x'), Checkpoint(2, 'x'*32)):
            self.assertFalse(eligible(invalid, invalid))

    def test_joint_rollback_negative_control(self):
        old = sample(1, 'synthetic-state-1')
        self.assertTrue(eligible(old, old))  # limitation, not a safety guarantee

if __name__ == '__main__':
    unittest.main()
