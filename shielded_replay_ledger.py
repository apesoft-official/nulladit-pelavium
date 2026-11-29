"""Synthetic research only. Node-local replay reservations, not a network ledger."""
import hashlib
import hmac
import math
import sqlite3
from contextlib import closing
from time import time


class DurableReplayLedger:
    """One local fixture DB and stable 32-byte fixture key per simulated node.

    Only keyed digests and expiry times are retained. Clock rollback, key
    mismatch, DB errors and capacity exhaustion fail closed. A committed
    reservation is intentionally not undone if subsequent delivery fails.
    """
    HORIZON = 300
    CAPACITY = 256

    def __init__(self, path, key, clock=time):
        if type(key) is not bytes or len(key) != 32:
            raise ValueError("invalid fixture key")
        self._path = path
        self._key = key
        self._clock = clock
        self._tag = self._mac(b"key-check", b"")
        self._operate()

    def _mac(self, domain, value):
        return hmac.digest(self._key, b"pelavium-replay-v1/" + domain + b"\x00" + value, "sha256")

    def _operate(self, digest=None):
        with closing(sqlite3.connect(self._path, timeout=5, isolation_level=None)) as db:
            db.execute("PRAGMA synchronous=FULL")
            db.execute("BEGIN IMMEDIATE")
            now = self._clock()
            if type(now) not in (int, float) or not math.isfinite(now) or now < 0:
                raise RuntimeError("invalid fixture clock")
            db.execute("CREATE TABLE IF NOT EXISTS meta (id INTEGER PRIMARY KEY CHECK(id=1), tag BLOB NOT NULL, last REAL NOT NULL)")
            db.execute("CREATE TABLE IF NOT EXISTS tombstone (tag BLOB PRIMARY KEY NOT NULL, expiry REAL NOT NULL)")
            row = db.execute("SELECT tag,last FROM meta WHERE id=1").fetchone()
            if row is None:
                if db.execute("SELECT 1 FROM tombstone LIMIT 1").fetchone():
                    raise RuntimeError("invalid replay ledger metadata")
                db.execute("INSERT INTO meta VALUES (1,?,?)", (self._tag, now))
            else:
                if not hmac.compare_digest(row[0], self._tag):
                    raise RuntimeError("replay ledger key mismatch")
                if now < row[1]:
                    raise RuntimeError("replay ledger clock rollback")
                db.execute("UPDATE meta SET last=? WHERE id=1", (now,))
            db.execute("DELETE FROM tombstone WHERE expiry<=?", (now,))
            result = "ok"
            if digest is not None:
                tag = self._mac(b"envelope", digest)
                if db.execute("SELECT 1 FROM tombstone WHERE tag=?", (tag,)).fetchone():
                    result = "duplicate"
                elif db.execute("SELECT count(*) FROM tombstone").fetchone()[0] >= self.CAPACITY:
                    result = "full"
                else:
                    db.execute("INSERT INTO tombstone VALUES (?,?)", (tag, now + self.HORIZON))
            db.commit()
        if result == "duplicate":
            raise PermissionError("request denied")
        if result == "full":
            raise OverflowError("submission capacity")

    def reserve(self, envelope_digest):
        if type(envelope_digest) is not bytes or len(envelope_digest) != hashlib.sha256().digest_size:
            raise ValueError("invalid envelope digest")
        self._operate(envelope_digest)

    def expire(self):
        self._operate()
