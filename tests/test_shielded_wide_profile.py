"""Research only. Wide opaque slots are capacity, not hybrid encryption proof."""
import json
import unittest
from collections import Counter
from secrets import token_bytes
from time import perf_counter_ns
from unittest.mock import patch

import shielded_cover_experiment as cover
from shielded_message_pool import (
    ShieldedMessagePool, SLOT_BYTES, WIDE_SLOT_BYTES, TOKEN_BYTES, BATCH_SLOTS,
)
from test_shielded_socket_experiment import socket_exchange

FRAME = TOKEN_BYTES + 2 + WIDE_SLOT_BYTES


class WideProfileTests(unittest.TestCase):
    def test_fixed_complete_frames_and_fragmented_transport(self):
        measurements = {}
        for rate in (0, 25):
            lengths = {True: [], False: []}
            elapsed = []
            budget = cover.CoverBudget(rate)
            for _ in range(16):
                # Two separately provisioned synthetic nodes, no public listener.
                for _node in range(2):
                    pool = ShieldedMessagePool(slot_bytes=WIDE_SLOT_BYTES)
                    scope = token_bytes(TOKEN_BYTES)
                    genuine = tuple(token_bytes(WIDE_SLOT_BYTES) for _ in range(3))
                    observed = []
                    def submit(target, frame):
                        started = perf_counter_ns()
                        # Same deterministic application-level chunking for both classes.
                        self.assertEqual(socket_exchange(target, (
                            frame[:17], frame[17:4096], frame[4096:])), b"\x01")
                        elapsed.append(perf_counter_ns() - started)
                        is_real = frame[-WIDE_SLOT_BYTES:] in genuine
                        lengths[is_real].append(len(frame))
                        observed.append(frame)
                    with patch.object(cover, "submit_frame", side_effect=submit):
                        evidence = cover.run_batch(pool, budget, scope, genuine)
                    self.assertEqual(evidence.frame_bytes, len(observed) * FRAME)
                    retrieved = pool.retrieve(pool.grant(scope, "retrieve", 30))
                    self.assertEqual(len(retrieved), BATCH_SLOTS)
                    self.assertEqual({len(s) for s in retrieved}, {WIDE_SLOT_BYTES})
                    self.assertTrue(set(genuine) <= set(retrieved))
                    dummy = {f[-WIDE_SLOT_BYTES:] for f in observed} - set(genuine)
                    self.assertFalse(dummy & set(retrieved))
                    self.assertEqual(socket_exchange(pool, (observed[0],)), b"\x00")
            self.assertEqual(Counter(lengths[True]), {FRAME: 96})
            self.assertEqual(Counter(lengths[False]), {FRAME: 32} if rate else {})
            record = {
                "genuine": len(lengths[True]), "cover": len(lengths[False]),
                "application_bytes_including_ack": len(elapsed) * (FRAME + 1),
                "mean_local_exchange_ns": sum(elapsed) // len(elapsed),
                "frame_bytes": FRAME,
            }
            if rate:
                # Disjoint balanced train/test samples from the equal-length
                # frame observations. Empirical size-only frequency classifier,
                # ties consistently predict genuine. No inferential privacy claim.
                train = Counter((n, label) for label in (True, False)
                                for n in lengths[label][:16])
                heldout = [(n, label) for label in (True, False)
                           for n in lengths[label][16:32]]
                correct = sum((train[n, True] >= train[n, False]) == label
                              for n, label in heldout)
                self.assertEqual(correct, 16)
                record.update(heldout_samples=32, balanced_size_accuracy=correct/32,
                              empirical_size_total_variation=0.0)
            measurements[str(rate)] = record
        print("WIDE_OPAQUE_EVIDENCE " + json.dumps(measurements, sort_keys=True))

    def test_profile_mismatch_and_oversize_rejected(self):
        with self.assertRaises(ValueError):
            ShieldedMessagePool(slot_bytes=WIDE_SLOT_BYTES + 1)
        wide = ShieldedMessagePool(slot_bytes=WIDE_SLOT_BYTES)
        narrow = ShieldedMessagePool()
        scope = token_bytes(TOKEN_BYTES)
        narrow_frame = cover.encode_frame(narrow.grant(scope, "submit", 30),
                                          token_bytes(SLOT_BYTES), 30)
        self.assertEqual(socket_exchange(wide, (narrow_frame,)), b"\x00")
        for size in (WIDE_SLOT_BYTES-1, WIDE_SLOT_BYTES+1):
            with self.assertRaises(ValueError):
                cover.encode_frame(wide.grant(scope, "submit", 30),
                                   token_bytes(size), 30, slot_bytes=WIDE_SLOT_BYTES)
        self.assertFalse(wide._envelopes)

if __name__ == "__main__":
    unittest.main()
