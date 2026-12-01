"""Synthetic transcript framing counterexamples, not a cryptographic protocol."""
import itertools
import unittest


def framed(fields):
    return b''.join(len(field).to_bytes(2, 'big') + field for field in fields)


class ContextFraming(unittest.TestCase):
    def test_ambiguous_concatenation(self):
        values = (b'a', b'aa', b'aaa')
        pairs = list(itertools.product(values, repeat=2))
        self.assertEqual(len({b''.join(pair) for pair in pairs}), 5)
        self.assertEqual(len({framed(pair) for pair in pairs}), 9)

    def test_context_changes_are_distinct(self):
        # Synthetic domain, account, operation, epoch, suite, nonce labels.
        choices = [(b'd1', b'd2'), (b'a1', b'a2'), (b'rotate', b'recover'),
                   (b'e1', b'e2'), (b'hybrid', b'classical'), (b'n1', b'n2')]
        contexts = list(itertools.product(*choices))
        self.assertEqual(len({framed(c) for c in contexts}), 64)

    def test_empty_and_boundary_fields(self):
        self.assertNotEqual(framed((b'', b'x')), framed((b'x', b'')))
        self.assertNotEqual(framed((b'a', b'bc')), framed((b'ab', b'c')))

    def test_length_overflow_fails(self):
        with self.assertRaises(OverflowError):
            framed((b'x' * 65536,))

    def test_binding_does_not_supply_authority(self):
        # A perfectly framed request can still lack an independent identity proof.
        request = framed((b'd1', b'a1', b'rotate', b'e1', b'hybrid', b'n1'))
        def model_accepts(wallet_ok, independent_ok):
            return bool(request) and wallet_ok and independent_ok
        self.assertFalse(model_accepts(True, False))
        self.assertTrue(model_accepts(True, True))

if __name__ == '__main__':
    unittest.main()
