"""RESEARCH ONLY -- NOT DEPLOYED.
Synthetic SQLite transaction model, no cryptography or network I/O.
Reference: RFC 9420 sections 8.1-8.2 (authenticated epoch/transcript state);
https://www.rfc-editor.org/rfc/rfc9420.html
NIST SP 800-227: https://doi.org/10.6028/NIST.SP.800-227
Hypothesis: after authentication, atomic receipt + delivery-state persistence
prevents acknowledgement of uncommitted work and supports idempotent retries.
Adversary can duplicate/reorder deliveries and interrupt a transaction; cannot
forge the abstract auth flag, compromise SQLite, or restore old DB snapshots.
All identifiers are synthetic. No claim of anonymity, durable hardware flush,
secure deletion, distributed exactly-once delivery, or cryptographic security.
A restored old snapshot is explicitly outside the guarantee. Real transport
must scope receipts to authenticated transcripts; reviewed standard primitives
remain unchanged. Do not publish receipt IDs or raw evidence on-chain.
"""
import sqlite3
import tempfile
import unittest
from pathlib import Path


class Interrupted(Exception):
    pass


def connect(path):
    db = sqlite3.connect(path)
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("CREATE TABLE IF NOT EXISTS delivery(scope TEXT, seq INTEGER, binding TEXT, PRIMARY KEY(scope,seq))")
    db.execute("CREATE TABLE IF NOT EXISTS receipt(scope TEXT, seq INTEGER, PRIMARY KEY(scope,seq), FOREIGN KEY(scope,seq) REFERENCES delivery(scope,seq))")
    db.commit()
    return db


def admit(db, scope, seq, binding, authenticated=True, cut=None):
    if not authenticated or not scope or type(seq) is not int or seq < 0 or not binding:
        return "rejected"
    with db:
        old = db.execute("SELECT binding FROM delivery WHERE scope=? AND seq=?", (scope,seq)).fetchone()
        if old:
            if old[0] != binding:
                return "conflict"
            if not db.execute("SELECT 1 FROM receipt WHERE scope=? AND seq=?", (scope,seq)).fetchone():
                return "inconsistent"
            return "duplicate"
        db.execute("INSERT INTO delivery VALUES (?,?,?)", (scope,seq,binding))
        if cut == "after_delivery":
            raise Interrupted()
        db.execute("INSERT INTO receipt VALUES (?,?)", (scope,seq))
        if cut == "after_receipt":
            raise Interrupted()
    # A receipt is eligible for transmission only after commit.
    if cut == "after_commit":
        raise Interrupted()
    return "committed"


class AtomicReceiptTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "synthetic.sqlite"
        self.db = connect(self.path)

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def reopen(self):
        self.db.close()
        self.db = connect(self.path)

    def counts(self):
        return tuple(self.db.execute("SELECT COUNT(*) FROM " + table).fetchone()[0]
                     for table in ("delivery", "receipt"))

    def test_rollback_at_each_uncommitted_boundary(self):
        for cut in ("after_delivery", "after_receipt"):
            with self.subTest(cut=cut):
                with self.assertRaises(Interrupted):
                    admit(self.db, "scope-a", 1, "binding-a", cut=cut)
                self.reopen()
                self.assertEqual(self.counts(), (0, 0))
        self.assertEqual(admit(self.db, "scope-a", 1, "binding-a"), "committed")

    def test_lost_ack_after_commit_retry(self):
        with self.assertRaises(Interrupted):
            admit(self.db, "scope-a", 1, "binding-a", cut="after_commit")
        self.reopen()
        self.assertEqual(admit(self.db, "scope-a", 1, "binding-a"), "duplicate")
        self.assertEqual(self.counts(), (1, 1))

    def test_conflicting_binding_does_not_overwrite(self):
        admit(self.db, "scope-a", 1, "binding-a")
        self.assertEqual(admit(self.db, "scope-a", 1, "binding-b"), "conflict")
        self.assertEqual(self.counts(), (1, 1))

    def test_scope_and_reordering(self):
        for scope, seq in (("scope-a", 3), ("scope-a", 1), ("scope-b", 1)):
            self.assertEqual(admit(self.db, scope, seq, "binding-a"), "committed")
        self.assertEqual(self.counts(), (3, 3))

    def test_unauthenticated_and_invalid_no_effect(self):
        self.assertEqual(admit(self.db, "scope-a", 1, "binding-a", False), "rejected")
        self.assertEqual(admit(self.db, "scope-a", -1, "binding-a"), "rejected")
        self.assertEqual(self.counts(), (0, 0))

    def test_inconsistent_state_fails_closed(self):
        # Negative control: legacy split transaction, not a real user record.
        self.db.execute("INSERT INTO delivery VALUES (?,?,?)", ("scope-a", 1, "binding-a"))
        self.db.commit()
        self.assertEqual(admit(self.db, "scope-a", 1, "binding-a"), "inconsistent")
        self.assertEqual(self.counts(), (1, 0))

    def test_rollback_snapshot_negative_control(self):
        # A second empty store models a restored pre-admission snapshot.
        # Atomic local transactions alone do not prove rollback resistance.
        admit(self.db, "scope-a", 1, "binding-a")
        old = connect(Path(self.tmp.name) / "old.sqlite")
        try:
            self.assertEqual(admit(old, "scope-a", 1, "binding-a"), "committed")
        finally:
            old.close()


if __name__ == "__main__":
    unittest.main()
