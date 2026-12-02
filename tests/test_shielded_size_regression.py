"""Research only: complete existing AEAD submission frame size regression.
Not a hybrid KEM, packet capture, or anonymity certification.
"""
import unittest
from secrets import token_bytes
from collections import Counter
from unittest.mock import patch
import shielded_cover_experiment as cover
from shielded_message_pool import ShieldedMessagePool, TOKEN_BYTES, SLOT_BYTES
from test_shielded_endpoint_experiment import seal, opened
from test_shielded_socket_experiment import socket_submit

class ShieldedSizeRegression(unittest.TestCase):
    def test_full_frame_lengths(self):
        key = token_bytes(32)
        lengths = (1, 7, 32, 64, 128, 256, 512, 768, 994)
        messages = tuple("x" * n for n in lengths)
        slots = seal(key, messages)
        real_sizes, dummy_sizes = [], []
        for i in range(0, len(slots), 3):
            pool = ShieldedMessagePool()
            scope = token_bytes(TOKEN_BYTES)
            batch = slots[i:i+3]
            frames = []
            def record(target, frame):
                frames.append(frame)
                socket_submit(target, frame)
            with patch.object(cover, "submit_frame", side_effect=record):
                evidence = cover.run_batch(pool, cover.CoverBudget(25), scope, batch)
            self.assertEqual((evidence.genuine, evidence.cover), (3, 1))
            for frame in frames:
                (real_sizes if frame[-SLOT_BYTES:] in batch else dummy_sizes).append(len(frame))
            decoded = opened(key, pool.retrieve(pool.grant(scope, "retrieve", 30)))
            self.assertEqual(Counter(x for x in decoded if x is not None), Counter(messages[i:i+3]))
        self.assertEqual(len(real_sizes), 9)
        self.assertEqual(len(dummy_sizes), 3)
        self.assertEqual(set(real_sizes), {cover.FRAME_BYTES})
        self.assertEqual(set(dummy_sizes), {cover.FRAME_BYTES})

if __name__ == "__main__":
    unittest.main()
