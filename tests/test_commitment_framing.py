"""RESEARCH ONLY — NOT DEPLOYED. Synthetic commitment framing experiment.

Production: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
Adversary: a passive observer of synthetic public hashes, or a party
substituting fields in a transcript. No real evidence or identifiers used.
Candidate gate: unambiguous, versioned, purpose-scoped encoding; independently
random secret blinding for low-entropy public commitments; separate signature
verification, freshness, authorization and disclosure review. A hash alone
establishes none of those. Hiding assumes unknown independent high-entropy
blinding and appropriate hash assumptions; this is not a security proof.
Tiny exhaustive blinding examples deliberately use insecure toy parameters.
Compare context-binding motivation: https://arxiv.org/abs/2609.21273
Entropy assumptions: https://arxiv.org/abs/2610.05766
Independent review required before production adoption.
"""
from hashlib import sha256
from itertools import product
import unittest


def frame(*fields):
    if len(fields) != 4 or any(type(f) is not bytes or len(f) > 65535 for f in fields):
        raise ValueError('four bounded byte fields required')
    return b'PELAVIUM-EXPERIMENT-v1\x00' + b''.join(
        len(f).to_bytes(2, 'big') + f for f in fields)


def digest(scope, epoch, event, blind):
    return sha256(frame(scope, epoch, event, blind)).digest()


class CommitmentFramingTests(unittest.TestCase):
    def test_ambiguous_concatenation(self):
        a, b = (b'ab', b'c'), (b'a', b'bc')
        self.assertEqual(b''.join(a), b''.join(b))
        self.assertNotEqual(frame(*a, b'e', b'r'), frame(*b, b'e', b'r'))

    def test_encoding_injective_on_toy_domain(self):
        fields = (b'', b'a', b'b', b'ab', b'ba', b'aa', b'bb')
        encodings = {frame(*parts) for parts in product(fields, repeat=4)}
        self.assertEqual(len(encodings), len(fields) ** 4)

    def test_context_binding(self):
        baseline = digest(b'claim', b'1', b'OK', b'r')
        for i in range(4):
            fields = [b'claim', b'1', b'OK', b'r']
            fields[i] += b'x'
            self.assertNotEqual(baseline, digest(*fields))

    def test_toy_blinding_is_not_hiding(self):
        # An observer can enumerate the entire tiny synthetic domain.
        events = (b'OK', b'RETRY', b'REJECT', b'UNKNOWN')
        target = digest(b'claim', b'1', events[2], bytes([173]))
        matches = [(e, n) for e in events for n in range(256)
                   if digest(b'claim', b'1', e, bytes([n])) == target]
        self.assertEqual(matches, [(events[2], 173)])

    def test_reused_blind_links_equal_inputs(self):
        self.assertEqual(digest(b'claim', b'1', b'OK', b'r'),
                         digest(b'claim', b'1', b'OK', b'r'))
        self.assertNotEqual(digest(b'claim', b'1', b'OK', b'r'),
                            digest(b'claim', b'1', b'OK', b's'))

    def test_invalid_fields(self):
        for args in ((b'a',), (b'a', b'b', b'c', 'd'),
                     (b'a', b'b', b'c', b'd' * 65536)):
            with self.assertRaises(ValueError):
                frame(*args)


if __name__ == '__main__':
    unittest.main()
