"""RESEARCH ONLY — NOT DEPLOYED.
NODSEL: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
Synthetic model of context binding, not a KEM, production wire format, or security proof.
References: NIST SP 800-227 (https://doi.org/10.6028/NIST.SP.800-227);
Gupta and Rana, 2026 preprint (https://arxiv.org/abs/2609.21273).
Threat model: active observer changes negotiation or purpose and reuses a tag;
fixed secret is synthetic. No real identifiers, traffic or evidence collected.
Goal: reject ambiguous encoding, role reflection and cross-purpose tag replay.
The length-prefix mapping is injective for a fixed ordered schema: each field
boundary is recovered from its preceding length. HMAC security is assumed,
not proved. No PQ, forward secrecy or post-compromise security claim.
"""
import hmac
import itertools
import unittest


def encode(fields):
    if len(fields) != 5:
        raise ValueError("expected version, suite, purpose, role, transcript")
    if any(type(f) is not bytes or len(f) > 4096 for f in fields):
        raise ValueError("invalid synthetic field")
    return b"PELAVIUM-TEST-CONTEXT-v1" + b"".join(
        len(f).to_bytes(4, "big") + f for f in fields
    )


def tag(key, fields):
    return hmac.digest(key, encode(fields), "sha256")


class TranscriptBindingModel(unittest.TestCase):
    key = b"synthetic-test-key" * 2
    baseline = (b"1", b"hybrid", b"confirm", b"sender", b"synthetic transcript")

    def test_raw_concatenation_counterexample(self):
        a = (b"1", b"ab", b"c", b"sender", b"t")
        b = (b"1", b"a", b"bc", b"sender", b"t")
        self.assertEqual(b"".join(a), b"".join(b))
        self.assertNotEqual(encode(a), encode(b))
        self.assertNotEqual(tag(self.key, a), tag(self.key, b))

    def test_exhaustive_small_alphabet(self):
        fields = (b"", b"a", b"b", b"ab", b"ba")
        seen = set()
        for item in itertools.product(fields, repeat=5):
            encoded = encode(item)
            self.assertNotIn(encoded, seen)
            seen.add(encoded)
        self.assertEqual(len(seen), 3125)

    def test_each_context_field_bound(self):
        original = tag(self.key, self.baseline)
        for i in range(5):
            changed = list(self.baseline)
            changed[i] += b"!"
            self.assertFalse(hmac.compare_digest(original, tag(self.key, changed)))

    def test_cross_purpose_replay_rejected(self):
        evidence = (b"1", b"hybrid", b"evidence", b"sender", b"synthetic transcript")
        self.assertFalse(hmac.compare_digest(tag(self.key, self.baseline), tag(self.key, evidence)))

    def test_reflection_rejected(self):
        receiver = (b"1", b"hybrid", b"confirm", b"receiver", b"synthetic transcript")
        self.assertFalse(hmac.compare_digest(tag(self.key, self.baseline), tag(self.key, receiver)))

    def test_deterministic_confirmation(self):
        self.assertTrue(hmac.compare_digest(tag(self.key, self.baseline), tag(self.key, tuple(self.baseline))))

    def test_invalid_fields(self):
        for fields in [(b"a",), (b"a",)*4 + (b"x"*4097,), (b"a",)*4 + ("x",)]:
            with self.assertRaises(ValueError):
                encode(fields)


if __name__ == "__main__":
    unittest.main()
