"""RESEARCH ONLY - NOT DEPLOYED. Synthetic durable freshness model.
NODSEL: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
Extends test_transcript_binding.py's negative replay result. Assumes a trusted
authenticated issuer, binding of scope/nonce/expiry to a verified transcript,
and a nondecreasing trusted integer clock. No operational keys or user data.
RFC 8446 section 8 (https://www.rfc-editor.org/rfc/rfc8446#section-8) motivates
single-authority replay state; NIST SP 800-227 (2025) motivates fresh nonces.
For a single SQLite authority, the candidate invariant is at most one committed
admission per scope/nonce during a ticket's authenticated lifetime. Atomicity
does not cover external effects; crashes can lose an admitted operation. No
distributed consensus, storage rollback resistance, constant-time behavior,
or real KEM integration is claimed. Separate databases are a negative control.
Expiry bounds storage retention, not evidence of misconduct. Capacity refusal
is a generic retryable denial, not evidence of malicious intent. Raw identifiers
and decisions must not be published. Review and deployment approval required.
"""
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


class Gate:
    def __init__(self, path, capacity=4, max_lifetime=10):
        if capacity < 1 or max_lifetime < 1:
            raise ValueError("positive bounds required")
        self.path = path
        self.capacity = capacity
        self.max_lifetime = max_lifetime
        with sqlite3.connect(path) as db:
            db.execute("CREATE TABLE IF NOT EXISTS used (scope BLOB, nonce BLOB, expires INTEGER NOT NULL, PRIMARY KEY(scope, nonce))")
            db.execute("CREATE TABLE IF NOT EXISTS clock (id INTEGER PRIMARY KEY CHECK(id=1), high INTEGER NOT NULL)")
            db.execute("INSERT OR IGNORE INTO clock VALUES(1, 0)")

    def admit(self, scope, nonce, issued, expires, now, verified):
        # The verified bit is a synthetic oracle, never a caller assertion in production.
        if (verified is not True or type(scope) is not bytes or not scope
                or type(nonce) is not bytes or len(nonce) != 32
                or any(type(t) is not int or not 0 <= t < 2**63
                       for t in (issued, expires, now))
                or not issued <= now < expires
                or not 0 < expires - issued <= self.max_lifetime):
            return False
        try:
            with sqlite3.connect(self.path, timeout=5) as db:
                db.execute("BEGIN IMMEDIATE")
                if now < db.execute("SELECT high FROM clock WHERE id=1").fetchone()[0]:
                    return False
                db.execute("UPDATE clock SET high=? WHERE id=1", (now,))
                db.execute("DELETE FROM used WHERE expires <= ?", (now,))
                if db.execute("SELECT 1 FROM used WHERE scope=? AND nonce=?",
                              (scope, nonce)).fetchone():
                    return False
                if db.execute("SELECT count(*) FROM used").fetchone()[0] >= self.capacity:
                    return False
                db.execute("INSERT INTO used VALUES(?,?,?)", (scope, nonce, expires))
                return True
        except sqlite3.Error:
            # Uncertain durability or unavailable authority must never grant admission.
            return False


class FreshnessTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = str(Path(self.temp.name) / "fresh.db")
        self.gate = Gate(self.path)

    def admit(self, nonce=1, scope=b"synthetic-issuer", issued=0, expires=10,
              now=1, verified=True, gate=None):
        return (gate or self.gate).admit(scope, nonce.to_bytes(32, "big"),
                                         issued, expires, now, verified)

    def test_same_ticket_replay(self):
        self.assertTrue(self.admit())
        self.assertFalse(self.admit())

    def test_restart_retains_admission(self):
        self.assertTrue(self.admit())
        self.assertFalse(self.admit(gate=Gate(self.path)))

    def test_concurrent_admission_has_one_winner(self):
        with ThreadPoolExecutor(max_workers=8) as pool:
            outcomes = list(pool.map(lambda _: self.admit(), range(32)))
        self.assertEqual(sum(outcomes), 1)

    def test_expiry_and_clock_rollback(self):
        self.assertTrue(self.admit())
        self.assertTrue(self.admit(nonce=2, issued=10, expires=20, now=10))
        self.assertFalse(self.admit(now=10))
        self.assertFalse(self.admit(now=9, gate=Gate(self.path)))

    def test_capacity_does_not_evict_live_entries(self):
        gate = Gate(self.path, capacity=1)
        self.assertTrue(self.admit(gate=gate))
        self.assertFalse(self.admit(nonce=2, gate=gate))
        self.assertFalse(self.admit(gate=gate))
        self.assertTrue(self.admit(nonce=2, issued=10, expires=20, now=10, gate=gate))

    def test_invalid_inputs_do_not_consume_nonce(self):
        self.assertFalse(self.admit(verified=False))
        self.assertFalse(self.admit(issued=2))
        self.assertFalse(self.admit(expires=11))
        self.assertTrue(self.admit())

    def test_scope_separation(self):
        self.assertTrue(self.admit())
        self.assertTrue(self.admit(scope=b"other-synthetic-issuer"))
        self.assertFalse(self.admit(scope=b"other-synthetic-issuer"))

    def test_unavailable_store_denies(self):
        Path(self.path).unlink()
        self.assertFalse(self.admit())

    def test_independent_authorities_negative_control(self):
        other = Gate(str(Path(self.temp.name) / "other.db"))
        self.assertTrue(self.admit())
        self.assertTrue(self.admit(gate=other))  # NOT network-wide replay resistance


if __name__ == "__main__":
    unittest.main()
