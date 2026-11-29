"""RESEARCH ONLY — NOT DEPLOYED. Synthetic endpoint AEAD compatibility test.

NODSEL: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
Uses the standard Web Crypto AES-GCM primitive already exercised by the public
evidence lab, through Node's built-in API; no new packages or private code.
This is NOT a NODSEL format, key agreement, ratchet, production authentication,
or a proof of metadata privacy. Fixture keys are randomly generated, supplied
only to the endpoint subprocess and discarded. Never use real messages/keys.
"""
import json
import shutil
import subprocess
import unittest
from collections import Counter
from secrets import token_bytes
from unittest.mock import patch

import shielded_cover_experiment as cover
from shielded_message_pool import ShieldedMessagePool, SLOT_BYTES, TOKEN_BYTES
from test_shielded_socket_experiment import socket_submit

# Fixed-length experimental slot: nonce (12), encrypted body (996), tag (16).
# A length prefix is INSIDE the encrypted body. Context is fixture-only.
ENDPOINT = r"""
import { webcrypto } from 'node:crypto';
import { readFileSync } from 'node:fs';
const { subtle } = webcrypto;
const input = JSON.parse(readFileSync(0, 'utf8'));
const key = await subtle.importKey('raw', Buffer.from(input.key, 'hex'),
    {name:'AES-GCM'}, false, ['encrypt','decrypt']);
const aad = new TextEncoder().encode('PELAVIUM synthetic endpoint fixture v1');
const options = iv => ({name:'AES-GCM', iv, additionalData:aad, tagLength:128});
const out = [];
for (const item of input.items) {
    if (input.op === 'seal') {
        const msg = Buffer.from(item, 'utf8');
        if (msg.length > 994) throw new Error('fixture input too long');
        const body = Buffer.from(webcrypto.getRandomValues(new Uint8Array(996)));
        body.writeUInt16BE(msg.length, 0);
        msg.copy(body, 2);
        const iv = webcrypto.getRandomValues(new Uint8Array(12));
        const ct = await subtle.encrypt(options(iv), key, body);
        out.push(Buffer.concat([Buffer.from(iv), Buffer.from(ct)]).toString('hex'));
    } else if (input.op === 'open') {
        const slot = Buffer.from(item, 'hex');
        try {
            if (slot.length !== 1024) throw new Error('bad slot');
            const body = Buffer.from(await subtle.decrypt(
                options(slot.subarray(0,12)), key, slot.subarray(12)));
            const n = body.readUInt16BE(0);
            if (n > 994) throw new Error('bad length');
            out.push(body.subarray(2,2+n).toString('utf8'));
        } catch {
            out.push(null); // endpoint rejection, no relay error oracle
        }
    } else throw new Error('unknown fixture operation');
}
process.stdout.write(JSON.stringify(out));
"""


def endpoint(op, key, items):
    node = shutil.which("node")
    if node is None:
        raise unittest.SkipTest("optional built-in Node Web Crypto runtime unavailable")
    request = json.dumps({"op": op, "key": key.hex(), "items": items})
    result = subprocess.run([node, "--input-type=module", "-e", ENDPOINT],
                            input=request, text=True, capture_output=True,
                            timeout=15, check=True)
    return json.loads(result.stdout)


def seal(key, messages):
    return tuple(bytes.fromhex(x) for x in endpoint("seal", key, messages))


def opened(key, slots):
    return endpoint("open", key, [x.hex() for x in slots])


class ShieldedEndpointExperimentTests(unittest.TestCase):
    def test_two_node_endpoint_authentication_and_dummy_rejection(self):
        keys = (token_bytes(32), token_bytes(32))
        scopes = (token_bytes(TOKEN_BYTES), token_bytes(TOKEN_BYTES))
        pools = (ShieldedMessagePool(), ShieldedMessagePool())
        messages = (("Synthetic alpha one", "Synthetic alpha two", "Synthetic alpha three"),
                    ("Synthetic beta one", "Synthetic beta two", "Synthetic beta three"))
        rejected = 0
        for index, (pool, scope, key, expected) in enumerate(zip(pools, scopes, keys, messages)):
            genuine = seal(key, expected)
            self.assertEqual({len(slot) for slot in genuine}, {SLOT_BYTES})
            self.assertEqual(len(set(genuine)), 3)
            # Fresh encryption of equal plaintext must not reproduce the slot.
            self.assertNotEqual(seal(key, (expected[0],))[0], genuine[0])
            frames = []

            def record(target, frame):
                frames.append(frame)
                socket_submit(target, frame)

            with patch.object(cover, "submit_frame", side_effect=record):
                evidence = cover.run_batch(pool, cover.CoverBudget(25), scope, genuine)
            self.assertEqual((evidence.genuine, evidence.cover), (3, 1))
            self.assertEqual({len(f) for f in frames}, {cover.FRAME_BYTES})
            cover_slots = {f[-SLOT_BYTES:] for f in frames} - set(genuine)
            self.assertEqual(len(cover_slots), 1)
            slots = pool.retrieve(pool.grant(scope, "retrieve", 30))
            self.assertEqual(len(slots), 4)
            decoded = opened(key, slots)
            self.assertEqual(Counter(x for x in decoded if x is not None), Counter(expected))
            self.assertEqual(decoded.count(None), 1)
            self.assertEqual(opened(keys[1-index], slots), [None]*4)
            self.assertEqual(opened(key, tuple(cover_slots)), [None])
            # Malicious relay substitutes one byte of a valid encrypted slot.
            tampered = genuine[0][:-1] + bytes([genuine[0][-1] ^ 1])
            self.assertEqual(opened(key, (tampered, genuine[0][:-1])), [None, None])
            other = pools[1-index]
            self.assertEqual(opened(key, other.retrieve(other.grant(scope, "retrieve", 30))), [None]*4)
            for f in frames:
                self.assertFalse(any(m.encode() in f for m in expected))
                # Replaying admission with the same spent capability is rejected.
                with self.assertRaises(PermissionError):
                    socket_submit(pool, f)
            rejected += 1 + 4 + 1 + 2 + 4
        print("SYNTHETIC_ENDPOINT_EVIDENCE " + json.dumps({
            "nodes": 2, "genuine_frames": 6, "cover_frames": 2,
            "genuine_decoded": 6, "endpoint_negative_cases": rejected,
            "slot_bytes": SLOT_BYTES, "submission_bytes": 8*cover.FRAME_BYTES,
            "note": "local synthetic AEAD fixture only; no NODSEL parity"
        }, sort_keys=True))

    def test_relay_scope_leakage_despite_uniform_frames(self):
        # A malicious relay can inspect its own capability-to-scope table.
        # No real identities or data are involved. A relay learns grouping,
        # even though the external frame contains no cleartext class marker.
        pool = ShieldedMessagePool()
        scope = token_bytes(TOKEN_BYTES)
        observed = []

        def record(target, frame):
            grant = target._grants[target._digest(frame[:TOKEN_BYTES])]
            observed.append(grant.scope)
            socket_submit(target, frame)

        with patch.object(cover, "submit_frame", side_effect=record):
            cover.run_batch(pool, cover.CoverBudget(25), scope,
                            tuple(token_bytes(SLOT_BYTES) for _ in range(3)))
        groups = sorted(Counter(observed).values())
        self.assertEqual(groups, [1, 3])
        # Knowing this synthetic batch model, a full-state relay can identify
        # the repeated scope; this is a negative result, not a mitigation.
        self.assertEqual(Counter(observed).most_common(1)[0][0], scope)
        print("SYNTHETIC_RELAY_SCOPE_EVIDENCE " + json.dumps({
            "group_sizes": groups, "cover_fraction": 0.25,
            "repeated_scope_identified": True}, sort_keys=True))


if __name__ == "__main__":
    unittest.main()
