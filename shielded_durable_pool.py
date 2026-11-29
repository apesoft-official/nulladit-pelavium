"""RESEARCH ONLY. Local synthetic pool with atomic SQLite admission.
No network listener, production key management, reward, or migration from
the old replay-only ledger. The relay still observes scope groupings and
stable ciphertext. SQLite deletion is not a secure-erasure guarantee.
"""
import hmac
import math
import sqlite3
from contextlib import closing
from hashlib import sha256
from secrets import token_bytes
from time import time

from shielded_message_pool import (
    ShieldedMessagePool, SLOT_BYTES, MAX_TTL, MAX_ENVELOPES, MAX_REPLAY,
    BATCH_SLOTS,
)


class DurableShieldedPool(ShieldedMessagePool):
    """Separate fixture DB; opaque ciphertext only; grants never persist."""
    def __init__(self, path, key, clock=time, *, slot_bytes=SLOT_BYTES):
        if type(key) is not bytes or len(key) != 32:
            raise ValueError("invalid fixture key")
        super().__init__(clock=clock, slot_bytes=slot_bytes)
        self._path = path
        self._key = key
        self._transaction()

    def _tag(self, domain, value):
        return hmac.digest(self._key, b"pelavium-durable-fixture-v1/" +
                           domain + b"\x00" + value, "sha256")

    def _transaction(self, submit=None, retrieve=None):
        with closing(sqlite3.connect(self._path, timeout=5, isolation_level=None)) as db:
            db.execute("PRAGMA synchronous=FULL")
            db.execute("BEGIN IMMEDIATE")
            now = self._clock()
            if type(now) not in (float, int) or not math.isfinite(now) or now < 0:
                raise RuntimeError("invalid fixture clock")
            tables = {r[0] for r in db.execute(
                "SELECT name FROM sqlite_master WHERE type='table'")}
            expected = {"pool_meta", "pool_slots"}
            if not tables:
                db.execute("CREATE TABLE pool_meta (id INTEGER PRIMARY KEY CHECK(id=1), "
                           "tag BLOB NOT NULL, last REAL NOT NULL, width INTEGER NOT NULL)")
                db.execute("CREATE TABLE pool_slots (tag BLOB PRIMARY KEY NOT NULL, "
                           "scope BLOB, payload BLOB, expiry REAL NOT NULL, replay REAL NOT NULL)")
                db.execute("INSERT INTO pool_meta VALUES (1,?,?,?)",
                           (self._tag(b"key", b""), now, self.slot_bytes))
            elif tables != expected:
                raise RuntimeError("unsupported fixture database")
            row = db.execute("SELECT tag,last,width FROM pool_meta WHERE id=1").fetchone()
            if (row is None or not hmac.compare_digest(row[0], self._tag(b"key", b""))
                    or now < row[1] or row[2] != self.slot_bytes):
                raise RuntimeError("fixture key, clock or profile mismatch")
            db.execute("UPDATE pool_meta SET last=? WHERE id=1", (now,))
            db.execute("DELETE FROM pool_slots WHERE replay<=?", (now,))
            db.execute("UPDATE pool_slots SET scope=NULL,payload=NULL "
                       "WHERE expiry<=? AND payload IS NOT NULL", (now,))
            result = ()
            if submit is not None:
                scope, envelope, ttl = submit
                tag = self._tag(b"envelope", sha256(envelope).digest())
                scope_tag = self._tag(b"scope", scope)
                if db.execute("SELECT 1 FROM pool_slots WHERE tag=?", (tag,)).fetchone():
                    raise PermissionError("request denied")
                if (db.execute("SELECT count(*) FROM pool_slots").fetchone()[0] >= MAX_REPLAY
                        or db.execute("SELECT count(*) FROM pool_slots WHERE payload IS NOT NULL").fetchone()[0] >= MAX_ENVELOPES
                        or db.execute("SELECT count(*) FROM pool_slots WHERE scope=?", (scope_tag,)).fetchone()[0] >= BATCH_SLOTS):
                    raise OverflowError("submission capacity")
                # Single row and transaction: no committed tombstone without
                # an admitted slot until the intended payload expiration.
                db.execute("INSERT INTO pool_slots VALUES (?,?,?,?,?)",
                           (tag, scope_tag, envelope, now + ttl, now + MAX_TTL))
            if retrieve is not None:
                scope_tag = self._tag(b"scope", retrieve)
                result = tuple(r[0] for r in db.execute(
                    "SELECT payload FROM pool_slots WHERE scope=? AND expiry>?",
                    (scope_tag, now)))
                if len(result) > BATCH_SLOTS or any(type(x) is not bytes or
                                                    len(x) != self.slot_bytes for x in result):
                    raise RuntimeError("invalid persisted slot")
            db.commit()
            return result

    def submit(self, token, envelope, ttl):
        if type(envelope) is not bytes or len(envelope) != self.slot_bytes:
            raise ValueError("invalid envelope size")
        if type(ttl) is not int or not 1 <= ttl <= MAX_TTL:
            raise ValueError("invalid envelope retention")
        with self._lock:
            self._prune(self._clock())
            scope = self._consume(token, "submit")
            self._transaction(submit=(scope, envelope, ttl))

    def retrieve(self, token):
        with self._lock:
            self._prune(self._clock())
            scope = self._consume(token, "retrieve")
            slots = list(self._transaction(retrieve=scope))
            slots.extend(token_bytes(self.slot_bytes) for _ in range(BATCH_SLOTS - len(slots)))
            self._random.shuffle(slots)
            return tuple(slots)

    def expire(self):
        with self._lock:
            self._prune(self._clock())
            self._transaction()
