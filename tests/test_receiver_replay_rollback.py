"""RESEARCH ONLY -- NOT DEPLOYED. Synthetic receiver replay state model.

Motivation: S. Kent, IP Encapsulating Security Payload (ESP), RFC 4303,
IETF Standards Track, December 2005, section 3.4.3,
https://www.rfc-editor.org/rfc/rfc4303.html .
The sliding-window idea is established. This project model examines
receiver rollback and delayed legitimate messages, not IPsec itself.
No external code is copied. No cryptographic implementation or proof.

Assume an independently authenticated epoch and sequence, a single
serialized receiver, and a rollback adversary who can replay previously
authenticated packets. An epoch change must actually invalidate old
authentication contexts; incrementing an unauthenticated label is unsafe.
The state model does not supply persistence or epoch authentication.
The safety property is at-most-once acceptance per authenticated epoch
when replay state is durable, and rejection while recovery is uncertain.
Late first deliveries can be rejected; that is not evidence of intent.
No real identifiers, content, network captures, telemetry or collection.
See docs/legal/weekly-2026-11-29.md: real replay records would require
necessity, access, custody and retention review by Canadian counsel.
NODSEL is unchanged: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
"""
import unittest
from itertools import permutations


class Receiver:
    def __init__(self, epoch=1, width=4):
        if width < 1:
            raise ValueError("width")
        self.epoch, self.width = epoch, width
        self.high, self.seen, self.ready = -1, set(), True

    def accept(self, epoch, seq, authenticated=True):
        if not self.ready or not authenticated or epoch != self.epoch or seq < 0:
            return False
        if seq <= self.high - self.width or seq in self.seen:
            return False
        self.high = max(self.high, seq)
        self.seen.add(seq)
        self.seen = {s for s in self.seen if s > self.high - self.width}
        return True


class ReplayStateTests(unittest.TestCase):
    def test_reorder_and_duplicate(self):
        for order in permutations(range(4)):
            r = Receiver()
            self.assertTrue(all(r.accept(1, s) for s in order))
            self.assertFalse(any(r.accept(1, s) for s in order))

    def test_late_first_delivery_not_proof_of_malice(self):
        r = Receiver(width=4)
        self.assertTrue(r.accept(1, 5))
        self.assertFalse(r.accept(1, 1))
        self.assertTrue(r.accept(1, 2))

    def test_unauthenticated_high_sequence_cannot_advance(self):
        r = Receiver()
        self.assertFalse(r.accept(1, 1000000, False))
        self.assertEqual(r.high, -1)
        self.assertTrue(r.accept(1, 0))

    def test_receiver_rollback_counterexample(self):
        r = Receiver()
        self.assertTrue(r.accept(1, 0))
        restored = Receiver()
        self.assertTrue(restored.accept(1, 0))  # unsafe lost replay state

    def test_fail_closed_then_distinct_authenticated_epoch(self):
        restored = Receiver()
        restored.ready = False
        self.assertFalse(restored.accept(1, 0))
        fresh = Receiver(epoch=2)
        self.assertFalse(fresh.accept(1, 0))
        self.assertTrue(fresh.accept(2, 0))
        self.assertFalse(fresh.accept(2, 0))

    def test_bounded_state(self):
        for width in range(1, 17):
            r = Receiver(width=width)
            for s in range(100):
                self.assertTrue(r.accept(1, s))
                self.assertLessEqual(len(r.seen), width)


if __name__ == "__main__":
    unittest.main()
