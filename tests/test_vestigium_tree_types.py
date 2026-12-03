"""Synthetic two-level hash-tree type separation; no production protocol."""
import hashlib
import itertools
import unittest


def digest(data):
    return hashlib.sha256(data).digest()


class TreeTypeTests(unittest.TestCase):
    def test_untyped_structural_alias(self):
        a, b = b'fixture-a', b'fixture-b'
        internal = digest(a) + digest(b)
        self.assertEqual(digest(internal), digest(digest(a) + digest(b)))

    def test_distinct_type_inputs(self):
        leaves = [bytes([i]) for i in range(32)]
        for a, b in itertools.product(leaves, repeat=2):
            children = digest(b'\x00' + a) + digest(b'\x00' + b)
            self.assertNotEqual(b'\x00' + children, b'\x01' + children)
            self.assertNotEqual(digest(b'\x00' + children), digest(b'\x01' + children))

    def test_order_binding(self):
        a, b = (digest(b'\x00' + x) for x in (b'a', b'b'))
        self.assertNotEqual(digest(b'\x01' + a + b), digest(b'\x01' + b + a))

    def test_duplicate_observations_not_independent(self):
        a = digest(b'\x00' + b'synthetic observation')
        self.assertEqual(len({a, a}), 1)
        self.assertNotEqual(digest(b'\x01' + a + a), a)
