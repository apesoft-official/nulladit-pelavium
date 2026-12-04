"""RESEARCH ONLY — NOT DEPLOYED. Original synthetic accounting regression."""
from fractions import Fraction
import unittest

from experiments.bsca_accounting import Counts
from experiments.bsca_delivery_cost import DeliveryCost


class DeliveryCostTests(unittest.TestCase):
    def test_matched_retry_and_fragmentation_scenarios(self):
        # Synthetic assumptions: 4096 bytes per envelope in either direction;
        # one cover per three genuine envelopes, not per unique message.
        # Rows give genuine submissions, genuine discoveries, exact total bytes.
        for scale in (1, 12):
            for submissions, discoveries, expected in (
                (24, 24, 262144),  # one frame in each direction
                (36, 30, 360448),  # extra attempts, same completed messages
                (48, 48, 524288),  # two frames in each direction
            ):
                with self.subTest(scale=scale, submissions=submissions, discoveries=discoveries):
                    counts = Counts(submissions * scale, submissions * scale // 3,
                                    discoveries * scale, discoveries * scale // 3, 4096, 4096)
                    result = DeliveryCost(counts, 24 * scale)
                    self.assertEqual(counts.total_bytes(), expected * scale)
                    self.assertEqual(result.bytes_per_delivered(), Fraction(expected, 24))
                    self.assertEqual(result.cover_bytes_per_delivered(), Fraction(expected, 96))

    def test_offline_pending_has_cost_without_completed_delivery(self):
        result = DeliveryCost(Counts(24, 8, 0, 0, 4096, 4096), 0)
        self.assertEqual(result.counts.total_bytes(), 131072)
        self.assertIsNone(result.bytes_per_delivered())
        self.assertIsNone(result.cover_bytes_per_delivered())

    def test_invalid_completion_counts(self):
        counts = Counts(6, 2, 3, 1, 4096, 4096)
        for value in (-1, 4, True, 1.0):
            with self.subTest(value=value), self.assertRaises(ValueError):
                DeliveryCost(counts, value)
        with self.assertRaises(ValueError):
            DeliveryCost(None, 0)

    def test_directional_rounding_changes_byte_share(self):
        # Abstract unequal directional sizes: not a proposed wire profile.
        # Both directions respect the cap but only one earns a cover envelope.
        counts = Counts(3, 1, 2, 0, 4096, 8192)
        result = DeliveryCost(counts, 2)
        self.assertEqual(counts.total_bytes(), 32768)
        self.assertEqual(Fraction(counts.overhead_bytes(), counts.total_bytes()), Fraction(1, 8))
        self.assertEqual(result.bytes_per_delivered(), 16384)
        self.assertEqual(result.cover_bytes_per_delivered(), 2048)
