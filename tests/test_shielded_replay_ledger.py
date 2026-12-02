"""Synthetic fixture tests only; not production or cryptographic assurance."""
import concurrent.futures
import hashlib
import sqlite3
import tempfile
import unittest
from pathlib import Path
from secrets import token_bytes

from shielded_message_pool import ShieldedMessagePool, SLOT_BYTES
from shielded_replay_ledger import DurableReplayLedger


class Clock:
    now = 1000
    def __call__(self):
        return self.now


class DurableReplayTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "node-a.sqlite"
        self.clock = Clock()
        self.key = token_bytes(32)
        self.scope = token_bytes(32)
        self.envelope = token_bytes(SLOT_BYTES)
        self.digest = hashlib.sha256(self.envelope).digest()

    def ledger(self):
        return DurableReplayLedger(self.path, self.key, self.clock)

    def node(self):
        return ShieldedMessagePool(self.clock, replay_ledger=self.ledger())

    def put(self, node, envelope=None):
        node.submit(node.grant(self.scope, "submit", 30),
                    self.envelope if envelope is None else envelope, 1)

    def test_restart_and_expiry_horizon(self):
        self.put(self.node())
        self.clock.now += 1
        with self.assertRaises(PermissionError):
            self.put(self.node())
        self.clock.now += 299
        self.put(self.node())

    def test_independent_node_isolation(self):
        self.put(self.node())
        other = DurableReplayLedger(Path(self.tmp.name) / "node-b.sqlite",
                                    token_bytes(32), self.clock)
        self.put(ShieldedMessagePool(self.clock, replay_ledger=other))

    def test_no_raw_scope_envelope_or_unkeyed_digest_in_database(self):
        self.put(self.node())
        raw = self.path.read_bytes()
        for value in (self.scope, self.envelope, self.digest, self.key):
            self.assertNotIn(value, raw)
        with sqlite3.connect(self.path) as db:
            rows = db.execute("SELECT tag, expiry FROM tombstone").fetchall()
        self.assertEqual(len(rows), 1)
        self.assertEqual(len(rows[0][0]), 32)

    def test_wrong_key_and_backward_clock_fail_closed(self):
        self.ledger().reserve(self.digest)
        with self.assertRaises(RuntimeError):
            DurableReplayLedger(self.path, token_bytes(32), self.clock)
        self.clock.now -= 1
        with self.assertRaises(RuntimeError):
            self.ledger()
        self.clock.now += 1
        with self.assertRaises(PermissionError):
            self.ledger().reserve(self.digest)

    def test_capacity_does_not_evict_live_tombstones(self):
        ledger = self.ledger()
        for i in range(ledger.CAPACITY):
            ledger.reserve(hashlib.sha256(str(i).encode()).digest())
        with self.assertRaises(OverflowError):
            ledger.reserve(self.digest)
        with self.assertRaises(PermissionError):
            ledger.reserve(hashlib.sha256(b"0").digest())
        self.clock.now += ledger.HORIZON
        ledger.reserve(self.digest)

    def test_concurrent_reservations_across_separate_connections(self):
        ledgers = [self.ledger() for _ in range(8)]
        def attempt(ledger):
            try:
                ledger.reserve(self.digest)
                return True
            except PermissionError:
                return False
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
            self.assertEqual(sum(executor.map(attempt, ledgers)), 1)

    def test_database_failure_does_not_accept_envelope(self):
        ledger = self.ledger()
        node = ShieldedMessagePool(self.clock, replay_ledger=ledger)
        # Replace the fixture DB with a directory to simulate unavailable storage.
        self.path.unlink()
        self.path.mkdir()
        with self.assertRaises(sqlite3.Error):
            self.put(node)
        self.assertNotIn(self.envelope, node.retrieve(node.grant(self.scope, "retrieve", 30)))

    def test_fixed_length_still_leaks_repeated_slots_to_payload_observer(self):
        node = self.node()
        # Keep the same stored envelope throughout this synthetic experiment.
        self.put(node)
        batches = [node.retrieve(node.grant(self.scope, "retrieve", 30))
                   for _ in range(8)]
        repeated = set(batches[0]).intersection(*(set(b) for b in batches[1:]))
        self.assertEqual(repeated, {self.envelope})
        self.assertEqual({sum(map(len, b)) for b in batches}, {4096})
