"""Synthetic VESTIGIUM review candidates. No traffic, identity or production keys.

Requires cryptography. This offline fixture has one epoch, one authorized
publisher and a tiny fixed roster. It makes no network or access decisions.
"""
from contextlib import closing
from dataclasses import dataclass, replace
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey


DOMAIN = "synthetic-pool"
EPOCH = 7
POLICY = "no-bulk-v1"


@dataclass(frozen=True)
class Event:
    domain: str
    epoch: int
    policy: str
    action: str
    nonce: bytes

    def encode(self):
        fields = [self.domain, self.epoch, self.policy, self.action, self.nonce.hex()]
        return b"fixture-request-v1\0" + json.dumps(
            fields, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def digest(label, *parts):
    h = sha256(label + b"\0")
    for part in parts:
        h.update(len(part).to_bytes(8, "big"))
        h.update(part)
    return h.digest()


def initialize(db):
    with closing(sqlite3.connect(db)) as con, con:
        con.execute("CREATE TABLE candidates (token BLOB PRIMARY KEY, seal BLOB NOT NULL)")


def submission(request_key, publisher_key, event):
    # Independent test keys and a private, random opening for this synthetic event.
    message = event.encode()
    key = request_key.public_key().public_bytes_raw()
    signature = request_key.sign(message)
    opening = os.urandom(32)
    seal = digest(b"fixture-opening", opening, key, message, signature)
    receipt = publisher_key.sign(b"fixture-denial-v1\0" + seal)
    return event, key, signature, opening, receipt


def record(db, roster, publisher, item):
    """True only for a new digest pair. The judge needs the original input too."""
    if item is None:
        return False
    event, key, signature, opening, receipt = item
    if (key not in roster or event.domain != DOMAIN or event.policy != POLICY
            or type(event.epoch) is not int or event.epoch != EPOCH
            or event.action not in ("list", "count")
            or type(event.nonce) is not bytes or len(event.nonce) != 16
            or len(opening) != 32):
        return False
    message = event.encode()
    seal = digest(b"fixture-opening", opening, key, message, signature)
    try:
        roster[key].verify(signature, message)
        publisher.verify(receipt, b"fixture-denial-v1\0" + seal)
    except InvalidSignature:
        return False
    # Deduplicate the underlying challenge, even with a new opening/receipt.
    token = digest(b"fixture-single-use", key, DOMAIN.encode(),
                   EPOCH.to_bytes(8, "big"), event.nonce)
    with closing(sqlite3.connect(db, timeout=10)) as con, con:
        cur = con.execute("INSERT INTO candidates VALUES (?, ?) "
                          "ON CONFLICT(token) DO NOTHING", (token, seal))
        return cur.rowcount == 1


class SignedReviewTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.db = Path(temp.name) / "fixture.sqlite"
        initialize(self.db)
        self.requester = Ed25519PrivateKey.generate()
        self.publisher = Ed25519PrivateKey.generate()
        pub = self.requester.public_key()
        self.roster = {pub.public_bytes_raw(): pub}
        self.event = Event(DOMAIN, EPOCH, POLICY, "list", os.urandom(16))
        self.item = submission(self.requester, self.publisher, self.event)

    def admit(self, item):
        return record(self.db, self.roster, self.publisher.public_key(), item)

    def test_no_input_no_requester_proof_or_unknown_key(self):
        e, k, _, salt, receipt = self.item
        self.assertFalse(self.admit(None))
        self.assertFalse(self.admit((e, k, b"", salt, receipt)))
        other = Ed25519PrivateKey.generate()
        self.assertFalse(self.admit(submission(other, self.publisher, e)))

    def test_signed_but_ineligible(self):
        for change in (dict(domain="other"), dict(epoch=6), dict(epoch=8),
                       dict(policy="other"), dict(action="retrieve"),
                       dict(action="route"), dict(action="other"), dict(nonce=b"")):
            event = replace(self.event, **change)
            self.assertFalse(self.admit(submission(self.requester, self.publisher, event)))

    def test_wrong_publisher_and_changed_opening(self):
        other = Ed25519PrivateKey.generate()
        self.assertFalse(self.admit(submission(self.requester, other, self.event)))
        e, k, sig, salt, receipt = self.item
        changed = bytes([salt[0] ^ 1]) + salt[1:]
        self.assertFalse(self.admit((e, k, sig, changed, receipt)))
        self.assertTrue(self.admit(self.item))

    def test_publisher_cannot_relabel_request(self):
        e, k, sig, salt, _ = self.item
        changed = replace(e, action="count")
        seal = digest(b"fixture-opening", salt, k, changed.encode(), sig)
        receipt = self.publisher.sign(b"fixture-denial-v1\0" + seal)
        self.assertFalse(self.admit((changed, k, sig, salt, receipt)))

    def test_reopened_db_rejects_duplicate_even_with_fresh_opening(self):
        self.assertTrue(self.admit(self.item))
        self.assertFalse(self.admit(self.item))
        second = submission(self.requester, self.publisher, self.event)
        self.assertNotEqual(self.item[3], second[3])
        self.assertFalse(self.admit(second))
        with closing(sqlite3.connect(self.db)) as con:
            sizes = con.execute("SELECT length(token), length(seal) FROM candidates")
            self.assertEqual(sizes.fetchall(), [(32, 32)])

    def test_distinct_challenges_and_nonce_reuse(self):
        self.assertTrue(self.admit(self.item))
        same = replace(self.event, action="count")
        self.assertFalse(self.admit(submission(self.requester, self.publisher, same)))
        fresh = replace(same, nonce=os.urandom(16))
        self.assertTrue(self.admit(submission(self.requester, self.publisher, fresh)))

    def test_multiple_receipts_do_not_mean_multiple_requests(self):
        # Compare synthetic stores offline. Sharing these tokens would link records.
        tokens, seals = set(), set()
        for i in range(4):
            db = self.db.with_name(f"copy-{i}.sqlite")
            initialize(db)
            item = submission(self.requester, self.publisher, self.event)
            self.assertTrue(record(db, self.roster, self.publisher.public_key(), item))
            with closing(sqlite3.connect(db)) as con:
                token, seal = con.execute("SELECT token, seal FROM candidates").fetchone()
                tokens.add(token)
                seals.add(seal)
        self.assertEqual((len(seals), len(tokens)), (4, 1))

    def test_separate_stores_do_not_share_replay_protection(self):
        # Negative control. Two independent stores can each accept the same event.
        other = self.db.with_name("second.sqlite")
        initialize(other)
        self.assertTrue(self.admit(self.item))
        self.assertTrue(record(other, self.roster, self.publisher.public_key(), self.item))


if __name__ == "__main__":
    unittest.main(verbosity=2)
