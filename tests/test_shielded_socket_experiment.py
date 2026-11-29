"""RESEARCH ONLY — NOT DEPLOYED. Synthetic socket-pair transport experiment.

Local connected OS sockets only; no listener, network endpoint, production
keys, receipts, financial features, or actual user traffic. See NODSEL:
https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic

Both envelope classes traverse the same bounded framing/acknowledgement path.
Application-byte accounting excludes kernel overhead and retrieval traffic.
An acceptance bit means local fixture admission, never delivery or PoS.
"""
import json
import socket
import unittest
from secrets import token_bytes
from time import perf_counter_ns
from unittest.mock import patch

import shielded_cover_experiment as cover
from shielded_cover_experiment import submit_frame as local_submit
from shielded_message_pool import ShieldedMessagePool, SLOT_BYTES, TOKEN_BYTES

ACK_BYTES = 1
TIMEOUT_SECONDS = 2


def socket_exchange(pool, chunks):
    """One bounded request per fresh connected socket pair; no public listener.

    Read through EOF before admission, so trailing or truncated bytes cannot
    commit a valid-looking prefix. Both classes use identical response shape.
    The caller is an isolated fixture, not a remotely accessible grant issuer.
    """
    frame_bytes = TOKEN_BYTES + 2 + pool.slot_bytes
    if (type(chunks) is not tuple or not chunks or len(chunks) > 16 or
            any(type(c) is not bytes for c in chunks) or
            sum(map(len, chunks)) > frame_bytes + 1):
        raise ValueError("invalid fixture input")
    client, relay = socket.socketpair()
    with client, relay:
        client.settimeout(TIMEOUT_SECONDS)
        relay.settimeout(TIMEOUT_SECONDS)
        for chunk in chunks:
            client.sendall(chunk)
        client.shutdown(socket.SHUT_WR)
        data = bytearray()
        while len(data) < frame_bytes + 1:
            part = relay.recv(min(127, frame_bytes + 1 - len(data)))
            if not part:
                break
            data.extend(part)
        accepted = False
        if len(data) == frame_bytes:
            try:
                local_submit(pool, bytes(data))
                accepted = True
            except (ValueError, PermissionError, OverflowError):
                pass
        relay.sendall(b"\x01" if accepted else b"\x00")
        relay.shutdown(socket.SHUT_WR)
        response = client.recv(ACK_BYTES + 1)
        if len(response) != ACK_BYTES or client.recv(1):
            raise RuntimeError("invalid fixture acknowledgement")
        return response


def socket_submit(pool, frame):
    if socket_exchange(pool, (frame,)) != b"\x01":
        raise PermissionError("fixture admission denied")


def measure(percent, batches=12):
    """Measure real local socket I/O, not WAN throughput or recipient latency."""
    if type(batches) is not int or not 1 <= batches <= 32:
        raise ValueError("invalid batch count")
    totals = dict(genuine=0, cover=0, request_bytes=0, ack_bytes=0,
                  local_exchange_ns=0, batch_ns=0, genuine_completion_ns=0)
    budgets = (cover.CoverBudget(percent), cover.CoverBudget(percent))

    def observed_submit(pool, frame):
        started = perf_counter_ns()
        socket_submit(pool, frame)
        totals["local_exchange_ns"] += perf_counter_ns() - started
        totals["request_bytes"] += len(frame)
        totals["ack_bytes"] += ACK_BYTES

    with patch.object(cover, "submit_frame", side_effect=observed_submit):
        for _ in range(batches):
            for budget in budgets:
                evidence = cover.run_batch(
                    ShieldedMessagePool(), budget, token_bytes(TOKEN_BYTES),
                    tuple(token_bytes(SLOT_BYTES) for _ in range(3)))
                totals["genuine"] += evidence.genuine
                totals["cover"] += evidence.cover
                totals["batch_ns"] += evidence.elapsed_ns
                totals["genuine_completion_ns"] += evidence.genuine_completion_ns
    frames = totals["genuine"] + totals["cover"]
    totals["mean_local_exchange_ns"] = totals.pop("local_exchange_ns") // frames
    totals["mean_batch_ns"] = totals.pop("batch_ns") // (2 * batches)
    totals["mean_genuine_completion_ns"] = totals.pop("genuine_completion_ns") // (2 * batches)
    return totals


class ShieldedSocketExperimentTests(unittest.TestCase):
    def test_two_nodes_shared_transport_and_cover_isolation(self):
        scope = token_bytes(TOKEN_BYTES)
        a, b = ShieldedMessagePool(), ShieldedMessagePool()
        genuine = tuple(token_bytes(SLOT_BYTES) for _ in range(3))
        frames = []

        def record(pool, frame):
            frames.append(frame)
            socket_submit(pool, frame)

        with patch.object(cover, "submit_frame", side_effect=record):
            evidence = cover.run_batch(a, cover.CoverBudget(25), scope, genuine)
        self.assertEqual((evidence.genuine, evidence.cover), (3, 1))
        self.assertEqual({len(f) for f in frames}, {cover.FRAME_BYTES})
        payloads = {f[-SLOT_BYTES:] for f in frames}
        dummy = payloads - set(genuine)
        self.assertEqual(len(dummy), 1)
        received = set(a.retrieve(a.grant(scope, "retrieve", 30)))
        self.assertTrue(set(genuine) <= received)
        self.assertFalse(dummy & received)
        self.assertFalse(payloads & set(b.retrieve(b.grant(scope, "retrieve", 30))))
        for frame in frames:
            self.assertEqual(socket_exchange(a, (frame,)), b"\x00")
            self.assertEqual(socket_exchange(b, (frame,)), b"\x00")
        with patch.object(cover, "submit_frame", side_effect=socket_submit):
            cover.run_batch(b, cover.CoverBudget(25), scope, genuine)
        self.assertTrue(set(genuine) <= set(b.retrieve(b.grant(scope, "retrieve", 30))))

    def test_fragmented_frame_truncation_and_trailing_byte(self):
        pool = ShieldedMessagePool()
        scope = token_bytes(TOKEN_BYTES)
        payload = token_bytes(SLOT_BYTES)
        frame = cover.encode_frame(pool.grant(scope, "submit", 30), payload, 30)
        self.assertEqual(socket_exchange(pool, (frame[:-1],)), b"\x00")
        self.assertEqual(socket_exchange(pool, (frame, b"x")), b"\x00")
        self.assertNotIn(payload, pool.retrieve(pool.grant(scope, "retrieve", 30)))
        self.assertEqual(socket_exchange(pool, (frame[:7], frame[7:400], frame[400:])), b"\x01")
        self.assertIn(payload, pool.retrieve(pool.grant(scope, "retrieve", 30)))

    def test_wrong_purpose_and_expired_grant(self):
        now = [100.0]
        pool = ShieldedMessagePool(clock=lambda: now[0])
        scope = token_bytes(TOKEN_BYTES)
        payload = token_bytes(SLOT_BYTES)
        wrong = cover.encode_frame(pool.grant(scope, "retrieve", 30), payload, 30)
        expired = cover.encode_frame(pool.grant(scope, "submit", 1), payload, 30)
        now[0] += 2
        for frame in (wrong, expired):
            self.assertEqual(socket_exchange(pool, (frame,)), b"\x00")
        self.assertNotIn(payload, pool.retrieve(pool.grant(scope, "retrieve", 30)))

    def test_accounting_and_count_leakage(self):
        baseline, padded = measure(0), measure(25)
        self.assertEqual((baseline["genuine"], padded["genuine"], padded["cover"]), (72, 72, 24))
        self.assertEqual(baseline["request_bytes"], 72 * cover.FRAME_BYTES)
        self.assertEqual(padded["request_bytes"], 96 * cover.FRAME_BYTES)
        self.assertEqual((baseline["ack_bytes"], padded["ack_bytes"]), (72, 96))
        self.assertGreater(padded["mean_local_exchange_ns"], 0)
        # The acknowledgement stream retains the same deterministic count leakage.
        ack_counts = [n + cover.CoverBudget(25).plan(n) for n in range(5)]
        self.assertEqual(ack_counts, [0, 1, 2, 4, 5])
        print("SYNTHETIC_SOCKET_EVIDENCE " + json.dumps(
            {"baseline": baseline, "cover_25_percent": padded,
             "fresh_budget_ack_counts": ack_counts}, sort_keys=True))


if __name__ == "__main__":
    unittest.main()
