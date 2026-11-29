"""Cover experiment regression tests; local synthetic frames only."""
import unittest
from secrets import token_bytes
from unittest.mock import patch

import shielded_cover_experiment as cover
from shielded_message_pool import ShieldedMessagePool, SLOT_BYTES


class ShieldedCoverExperimentTests(unittest.TestCase):
    def test_exact_default_rate_and_carry(self):
        budget = cover.CoverBudget()
        self.assertEqual([budget.plan(1) for _ in range(9)], [0, 0, 1] * 3)
        self.assertEqual(budget.plan(0), 0)
        self.assertEqual(budget.plan(3), 1)

    def test_configurable_rate_and_bounds(self):
        for rate in (0, 10, 25, 33, 50):
            b = cover.CoverBudget(rate)
            n = sum(b.plan(1) for _ in range(100))
            self.assertEqual(n, 100 * rate // (100 - rate))
        for value in (-1, 51, True, 25.0):
            with self.assertRaises(ValueError):
                cover.CoverBudget(value)
        for value in (-1, 5, True):
            with self.assertRaises(ValueError):
                cover.CoverBudget().plan(value)

    def test_both_classes_same_frame_and_path_two_nodes(self):
        scope = token_bytes(32)
        payloads = tuple(token_bytes(SLOT_BYTES) for _ in range(3))
        a, b = ShieldedMessagePool(), ShieldedMessagePool()
        frames = []
        original = cover.submit_frame

        def record(node, frame):
            frames.append(frame)
            original(node, frame)

        with patch.object(cover, "submit_frame", side_effect=record):
            result = cover.run_batch(a, cover.CoverBudget(), scope, payloads)
            self.assertEqual((result.genuine, result.cover), (3, 1))
            self.assertEqual(result.frame_bytes, 4 * cover.FRAME_BYTES)
            self.assertEqual(len(frames), 4)
            self.assertEqual({len(f) for f in frames}, {cover.FRAME_BYTES})
            wire_payloads = {f[-SLOT_BYTES:] for f in frames}
            synthetic = wire_payloads - set(payloads)
            self.assertEqual(len(synthetic), 1)
            received = set(a.retrieve(a.grant(scope, "retrieve", 30)))
            self.assertTrue(set(payloads) <= received)
            self.assertFalse(synthetic & received)
            self.assertFalse(wire_payloads & set(b.retrieve(b.grant(scope, "retrieve", 30))))
            for frame in frames:
                with self.assertRaises(PermissionError):
                    original(b, frame)
                with self.assertRaises(PermissionError):
                    original(a, frame)
            cover.run_batch(b, cover.CoverBudget(), scope, payloads)
            self.assertTrue(set(payloads) <= set(b.retrieve(b.grant(scope, "retrieve", 30))))

    def test_malformed_and_wrong_purpose_frame(self):
        p = ShieldedMessagePool()
        scope = token_bytes(32)
        data = token_bytes(SLOT_BYTES)
        for invalid in (b"", b"x" * (cover.FRAME_BYTES + 1), None):
            with self.assertRaises(ValueError):
                cover.submit_frame(p, invalid)
        token = p.grant(scope, "retrieve", 30)
        with self.assertRaises(PermissionError):
            cover.submit_frame(p, cover.encode_frame(token, data, 30))
        with self.assertRaises(ValueError):
            cover.run_batch(p, cover.CoverBudget(), scope, (b"short",))

    def test_measurement_and_count_leakage(self):
        baseline = cover.isolated_experiment(0, 2)
        padded = cover.isolated_experiment(25, 2)
        self.assertEqual(baseline["genuine"], 12)
        self.assertEqual(padded["genuine"], 12)
        self.assertEqual(padded["cover"], 4)
        self.assertEqual(baseline["submission_frame_bytes"], 12 * cover.FRAME_BYTES)
        self.assertEqual(padded["submission_frame_bytes"], 16 * cover.FRAME_BYTES)
        self.assertGreater(padded["mean_local_batch_ns"], 0)
        self.assertGreater(padded["mean_local_genuine_completion_ns"], 0)
        # Negative privacy result: known initial budget and batch count reveal
        # genuine count exactly, despite same-size frames and randomized order.
        observed_counts = [n + cover.CoverBudget().plan(n) for n in range(5)]
        self.assertEqual(observed_counts, [0, 1, 2, 4, 5])
        self.assertEqual(len(set(observed_counts)), 5)

    def test_low_rate_carries_across_experiment(self):
        self.assertEqual(cover.isolated_experiment(10, 3)["cover"], 2)

    def test_report_local_measurements(self):
        import json
        baseline = cover.isolated_experiment(0)
        padded = cover.isolated_experiment(25)
        self.assertEqual((baseline["genuine"], padded["genuine"], padded["cover"]),
                         (72, 72, 24))
        print("SYNTHETIC_COVER_EVIDENCE " + json.dumps(
            {"baseline": baseline, "cover_25_percent": padded}, sort_keys=True))

    def test_idle_does_not_generate_traffic(self):
        p = ShieldedMessagePool()
        result = cover.run_batch(p, cover.CoverBudget(), token_bytes(32), ())
        self.assertEqual((result.cover, result.frame_bytes, result.genuine_completion_ns), (0, 0, 0))


if __name__ == "__main__":
    unittest.main()
