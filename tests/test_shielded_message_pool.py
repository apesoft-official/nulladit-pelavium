"""Synthetic fixture tests for the off-chain research pool, not anonymity tests."""
import concurrent.futures
import unittest
from secrets import token_bytes

from shielded_message_pool import (
    ShieldedMessagePool, SLOT_BYTES, BATCH_SLOTS, MAX_TTL, MAX_GRANTS
)

class Clock:
    now = 1000
    def __call__(self):
        return self.now

class ShieldedMessagePoolTests(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()
        self.a = ShieldedMessagePool(self.clock)
        self.b = ShieldedMessagePool(self.clock)
        self.alice = token_bytes(32)
        self.bob = token_bytes(32)
        self.envelope = token_bytes(SLOT_BYTES)

    def put(self, node, scope, envelope, ttl=30):
        node.submit(node.grant(scope, "submit", 30), envelope, ttl)

    def get(self, node, scope):
        return node.retrieve(node.grant(scope, "retrieve", 30))

    def test_two_node_isolation_and_recipient_scope(self):
        # Simulated two-node replication by a trusted fixture, not a transport.
        self.put(self.a, self.alice, self.envelope)
        self.assertNotIn(self.envelope, self.get(self.b, self.alice))
        self.put(self.b, self.alice, self.envelope)
        for node in (self.a, self.b):
            self.assertIn(self.envelope, self.get(node, self.alice))
            self.assertNotIn(self.envelope, self.get(node, self.bob))

    def test_cross_node_and_wrong_purpose_denied(self):
        grant = self.a.grant(self.alice, "retrieve", 30)
        with self.assertRaisesRegex(PermissionError, "^request denied$"):
            self.b.retrieve(grant)
        with self.assertRaises(PermissionError):
            self.a.submit(grant, self.envelope, 10)
        self.a.retrieve(grant)

    def test_unknown_and_malformed_grants_denied(self):
        for token in (token_bytes(32), b"", "wallet", None):
            with self.assertRaisesRegex(PermissionError, "^request denied$"):
                self.a.retrieve(token)

    def test_single_use_retrieval(self):
        grant = self.a.grant(self.alice, "retrieve", 30)
        self.a.retrieve(grant)
        with self.assertRaises(PermissionError):
            self.a.retrieve(grant)

    def test_single_use_submission(self):
        grant = self.a.grant(self.alice, "submit", 30)
        self.a.submit(grant, self.envelope, 30)
        with self.assertRaises(PermissionError):
            self.a.submit(grant, token_bytes(SLOT_BYTES), 30)

    def test_envelope_replay_under_fresh_grant(self):
        self.put(self.a, self.alice, self.envelope, 1)
        self.clock.now += 1
        self.assertNotIn(self.envelope, self.get(self.a, self.alice))
        with self.assertRaises(PermissionError):
            self.put(self.a, self.bob, self.envelope)
        self.clock.now += MAX_TTL
        # Explicit limitation: the in-memory replay horizon is bounded.
        self.put(self.a, self.alice, self.envelope)

    def test_expired_grant(self):
        grant = self.a.grant(self.alice, "retrieve", 1)
        self.clock.now += 1
        with self.assertRaises(PermissionError):
            self.a.retrieve(grant)

    def test_expired_envelope(self):
        self.put(self.a, self.alice, self.envelope, 1)
        self.clock.now += 1
        self.a.expire()
        self.assertNotIn(self.envelope, self.get(self.a, self.alice))

    def test_fixed_response_size_for_all_occupancies(self):
        # Exact application payload sizes, not measured network traffic.
        observations = []
        for n in range(BATCH_SLOTS + 1):
            if n:
                self.put(self.a, self.alice, token_bytes(SLOT_BYTES))
            for _ in range(8):
                batch = self.get(self.a, self.alice)
                self.assertEqual(len(batch), BATCH_SLOTS)
                self.assertTrue(all(len(x) == SLOT_BYTES for x in batch))
                observations.append(sum(map(len, batch)))
        self.assertEqual(set(observations), {BATCH_SLOTS * SLOT_BYTES})

    def test_per_scope_capacity(self):
        for _ in range(BATCH_SLOTS):
            self.put(self.a, self.alice, token_bytes(SLOT_BYTES))
        with self.assertRaises(OverflowError):
            self.put(self.a, self.alice, self.envelope)
        self.put(self.a, self.bob, self.envelope)

    def test_grant_capacity_counts_spent_grants(self):
        for _ in range(MAX_GRANTS):
            self.get(self.a, self.alice)
        with self.assertRaises(OverflowError):
            self.a.grant(self.alice, "retrieve", 30)
        self.clock.now += 30
        self.get(self.a, self.alice)

    def test_invalid_retention_and_envelope_size(self):
        for ttl in (0, MAX_TTL + 1, True):
            with self.assertRaises(ValueError):
                self.a.grant(self.alice, "retrieve", ttl)
        with self.assertRaises(ValueError):
            self.a.grant(self.alice, "enumerate", 30)
        with self.assertRaises(ValueError):
            self.put(self.a, self.alice, b"fixture")
        for ttl in (0, MAX_TTL + 1, True):
            with self.assertRaises(ValueError):
                self.put(self.a, self.alice, self.envelope, ttl)

    def test_concurrent_replay_only_one_succeeds(self):
        grant = self.a.grant(self.alice, "retrieve", 30)
        def attempt(_):
            try:
                self.a.retrieve(grant)
                return True
            except PermissionError:
                return False
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
            self.assertEqual(sum(executor.map(attempt, range(16))), 1)
