"""Synthetic research tests; no production messages or keys."""
import sqlite3
import unittest
from pathlib import Path
from secrets import token_bytes
from tempfile import TemporaryDirectory

import shielded_cover_experiment as cover
from shielded_durable_pool import DurableShieldedPool
from shielded_message_pool import TOKEN_BYTES, WIDE_SLOT_BYTES, BATCH_SLOTS, MAX_TTL
from test_shielded_socket_experiment import socket_exchange


class DurableShieldedPoolTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "pool.sqlite"
        self.key = token_bytes(32)
        self.scope = token_bytes(TOKEN_BYTES)
        self.now = 1000
        self.pool = self.open()

    def open(self):
        return DurableShieldedPool(self.path, self.key, lambda: self.now,
                                   slot_bytes=WIDE_SLOT_BYTES)

    def submit(self, pool, slot, ttl=30):
        pool.submit(pool.grant(self.scope, "submit", 30), slot, ttl)

    def retrieve(self, pool, scope=None):
        return pool.retrieve(pool.grant(scope or self.scope, "retrieve", 30))

    def test_restart_before_first_retrieval(self):
        slots = tuple(token_bytes(WIDE_SLOT_BYTES) for _ in range(3))
        for slot in slots:
            frame = cover.encode_frame(self.pool.grant(self.scope, "submit", 30),
                                       slot, 30, slot_bytes=WIDE_SLOT_BYTES)
            self.assertEqual(socket_exchange(self.pool, (frame[:17], frame[17:])), b"\x01")
        old = self.pool.grant(self.scope, "retrieve", 30)
        self.now += 15
        restarted = self.open()
        with self.assertRaises(PermissionError):
            restarted.retrieve(old)
        received = self.retrieve(restarted)
        self.assertEqual(len(received), BATCH_SLOTS)
        self.assertTrue(set(slots) <= set(received))
        self.assertFalse(set(slots) & set(self.retrieve(restarted, token_bytes(TOKEN_BYTES))))
        for slot in slots:
            with self.assertRaises(PermissionError):
                self.submit(restarted, slot)
        self.now += 15
        self.assertFalse(set(slots) & set(self.retrieve(self.open())))
        for slot in slots:
            with self.assertRaises(PermissionError):
                self.submit(self.open(), slot)
        self.now += MAX_TTL
        self.submit(self.open(), slots[0])

    def test_atomic_failure_does_not_leave_tombstone(self):
        slot = token_bytes(WIDE_SLOT_BYTES)
        with sqlite3.connect(self.path) as db:
            db.execute("CREATE TRIGGER synthetic_fault BEFORE INSERT ON pool_slots "
                       "BEGIN SELECT RAISE(ABORT, 'synthetic insertion failure'); END")
        with self.assertRaises(sqlite3.IntegrityError):
            self.submit(self.pool, slot)
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM pool_slots").fetchone()[0], 0)
            db.execute("DROP TRIGGER synthetic_fault")
        self.submit(self.open(), slot)
        self.assertIn(slot, self.retrieve(self.open()))

    def test_reopened_capacity_is_enforced(self):
        slots = [token_bytes(WIDE_SLOT_BYTES) for _ in range(BATCH_SLOTS+1)]
        for slot in slots[:-1]:
            self.submit(self.open(), slot)
        with self.assertRaises(OverflowError):
            self.submit(self.open(), slots[-1])
        self.assertEqual(set(self.retrieve(self.open())), set(slots[:-1]))

    def test_key_clock_and_profile_mismatch(self):
        with self.assertRaises(RuntimeError):
            DurableShieldedPool(self.path, token_bytes(32), lambda: self.now,
                                slot_bytes=WIDE_SLOT_BYTES)
        with self.assertRaises(RuntimeError):
            DurableShieldedPool(self.path, self.key, lambda: self.now)
        self.now -= 1
        with self.assertRaises(RuntimeError):
            self.open()

    def test_cover_isolation_across_restart(self):
        genuine = tuple(token_bytes(WIDE_SLOT_BYTES) for _ in range(3))
        result = cover.run_batch(self.pool, cover.CoverBudget(25), self.scope, genuine)
        self.assertEqual((result.genuine, result.cover), (3, 1))
        received = self.retrieve(self.open())
        self.assertTrue(set(genuine) <= set(received))
        self.assertEqual(len(received), 4)
        with sqlite3.connect(self.path) as db:
            stored = {r[0] for r in db.execute("SELECT payload FROM pool_slots")}
        self.assertEqual(len(stored), 4)
        self.assertFalse((stored - set(genuine)) & set(received))


if __name__ == "__main__":
    unittest.main()
