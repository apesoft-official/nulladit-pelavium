"""Research only: synthetic prefix commitments, not a production verifier."""
import hashlib
import hmac
import itertools
import unittest

KEY = b'public synthetic fixture key'


def checkpoint(records):
    root = hashlib.sha256(b'fixture-prefix-v1').digest()
    for record in records:
        root = hashlib.sha256(b'\x01' + root + bytes([record])).digest()
    body = len(records).to_bytes(8, 'big') + root
    return body, hmac.digest(KEY, body, 'sha256')


def authenticated(cp):
    body, tag = cp
    return hmac.compare_digest(tag, hmac.digest(KEY, body, 'sha256'))


def extends(old, records):
    size = int.from_bytes(old[0][:8], 'big')
    return (authenticated(old) and len(records) >= size
            and checkpoint(records[:size]) == old)


class CheckpointFreshnessTests(unittest.TestCase):
    def test_valid_old_commitment_is_not_fresh(self):
        old, new = checkpoint((1,)), checkpoint((1, 2))
        self.assertTrue(authenticated(old) and authenticated(new))
        self.assertFalse(extends(new, (1,)))

    def test_equal_size_conflict(self):
        self.assertTrue(authenticated(checkpoint((1, 3))))
        self.assertFalse(extends(checkpoint((1, 2)), (1, 3)))

    def test_exhaustive_prefix_relation(self):
        sequences = [x for n in range(5) for x in itertools.product(range(2), repeat=n)]
        self.assertEqual(len(sequences)**2, 961)
        for old, new in itertools.product(sequences, repeat=2):
            self.assertEqual(extends(checkpoint(old), new), new[:len(old)] == old)

    def test_lost_local_anchor_removes_rollback_detection(self):
        self.assertFalse(extends(checkpoint((1, 2)), (1,)))
        self.assertTrue(extends(checkpoint(()), (1,)))

    def test_modified_authenticator_rejected(self):
        body, tag = checkpoint((1,))
        self.assertFalse(extends((body, bytes([tag[0] ^ 1]) + tag[1:]), (1, 2)))
