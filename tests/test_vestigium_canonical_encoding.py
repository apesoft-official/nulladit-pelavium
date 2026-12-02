"""RESEARCH ONLY: synthetic evidence serialization, not a wire format."""
import itertools
import struct
import unittest


def frame(fields):
    if len(fields) != 2 or any(type(x) is not bytes or len(x) > 16 for x in fields):
        raise ValueError('invalid fixture fields')
    return b'fixture-v1\x00' + b''.join(struct.pack('>H', len(x)) + x for x in fields)


class FramingTests(unittest.TestCase):
    def test_ambiguous_unframed(self):
        a, b = (b'a', b'bc'), (b'ab', b'c')
        self.assertEqual(b''.join(a), b''.join(b))
        self.assertNotEqual(frame(a), frame(b))

    def test_exhaustive_small_domain(self):
        values = [bytes(x) for n in range(4) for x in itertools.product(range(3), repeat=n)]
        pairs = list(itertools.product(values, repeat=2))
        self.assertEqual(len(pairs), 1600)
        self.assertEqual(len({frame(p) for p in pairs}), len(pairs))

    def test_field_order(self):
        self.assertNotEqual(frame((b'a', b'b')), frame((b'b', b'a')))

    def test_invalid_schema(self):
        for fields in [(b'a',), (b'a', b'b', b'c'), ('a', b'b'), (b'a'*17, b'b')]:
            with self.assertRaises(ValueError):
                frame(fields)


if __name__ == '__main__':
    unittest.main()
