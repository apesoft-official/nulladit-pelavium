"""Synthetic scheduler configuration boundary regressions."""
import unittest

from pelavium_v1 import AccumulatedPoolScheduler, OPAQUE_ID_BYTES


class EpochBoundsTests(unittest.TestCase):
    def test_reject_epochs_not_representable_in_existing_encoding(self):
        for epoch in (-1, 1 << 64, 1 << 128, True, False, 0.0, "1", None):
            with self.subTest(epoch=epoch):
                with self.assertRaisesRegex(ValueError, "unsigned 64 bits"):
                    AccumulatedPoolScheduler(epoch=epoch)

    def test_valid_epoch_boundaries_preserve_enrollment(self):
        for epoch in (0, 1, (1 << 64) - 1):
            with self.subTest(epoch=epoch):
                scheduler = AccumulatedPoolScheduler(epoch=epoch)
                token = bytes(OPAQUE_ID_BYTES)
                scheduler.enroll_registered_wallet(token, now=0)
                self.assertEqual(scheduler.epoch, epoch)
                self.assertEqual(int.from_bytes(epoch.to_bytes(8, "big"), "big"), epoch)
                for direction in ("inbound", "outbound"):
                    self.assertIn(token, scheduler.participants[direction])
                    self.assertEqual(scheduler.cover_share(direction), 0.0)
