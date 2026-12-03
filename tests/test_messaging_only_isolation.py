"""RESEARCH ONLY — NOT DEPLOYED. Messaging-only isolation regression.
Original NULLADIT tests, no external code or dependencies.
NODSEL: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
"""
import random
import unittest

import pelavium_v1 as pool


class MessagingOnlyIsolation(unittest.TestCase):
    def scheduler(self, **kwargs):
        rng = random.Random(621)
        return pool.AccumulatedPoolScheduler(
            random_sources={d: random.Random(i) for i, d in enumerate(pool.DIRECTIONS)},
            random_bytes=rng.randbytes, messaging_only=True, **kwargs
        )

    def test_no_reward_metadata_and_fixed_cell_accounting(self):
        scheduler = self.scheduler()
        token = bytes(32)
        scheduler.enroll_registered_wallet(token, now=0)
        for direction in pool.DIRECTIONS:
            for group in range(32):
                for _ in range(3):
                    cell = scheduler.emit_real(direction, token, bytes(pool.CELL_BYTES), now=group)
                    self.assertEqual(len(cell.serialized()), pool.CELL_BYTES)
                    self.assertIsNone(cell.cover_authorization)
                cover = scheduler.allocate_cover(direction, now=group)
                self.assertEqual(len(cover.serialized()), pool.CELL_BYTES)
                self.assertIsNone(cover.cover_authorization)
            self.assertEqual(scheduler.real_totals[direction], 96)
            self.assertEqual(scheduler.cover_totals[direction], 32)
            self.assertEqual(scheduler.cover_share(direction), .25)
            self.assertEqual(scheduler.available_cover(direction), 0)
            self.assertIsNone(scheduler.allocate_cover(direction, now=32))
            self.assertEqual(scheduler._reward_authorizations[direction], {})
            self.assertIsNone(scheduler.consume_reward_authorization(direction, bytes(32), now=32))
        self.assertIsNone(scheduler.authorization_bytes)
        self.assertFalse(pool.production_ready())
        print("MESSAGING_ONLY 192 genuine 64 cover 1048576 application bytes 0 reward records")

    def test_reject_reward_configuration_and_ledger(self):
        for invalid in (None, 0, 1, "true", [], {}):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    pool.AccumulatedPoolScheduler(messaging_only=invalid)
        with self.assertRaises(ValueError):
            self.scheduler(authorization_bytes=lambda n: bytes(n))
        def unexpected_verifier(*args):
            self.fail("Messaging-only mode must not call a reward verifier")
        with self.assertRaisesRegex(ValueError, "disabled"):
            pool.CoverRewardLedger(self.scheduler(), unexpected_verifier)

    def test_invalid_cell_does_not_consume_messaging_only_credit(self):
        scheduler = pool.AccumulatedPoolScheduler(
            messaging_only=True, random_bytes=lambda n: b"short"
        )
        token = bytes(32)
        scheduler.enroll_registered_wallet(token, now=0)
        for direction in pool.DIRECTIONS:
            for _ in range(3):
                scheduler.emit_real(direction, token, bytes(pool.CELL_BYTES), now=0)
            before = tuple(scheduler.events[direction])
            with self.assertRaises(ValueError):
                scheduler.allocate_cover(direction, now=1)
            self.assertEqual(tuple(scheduler.events[direction]), before)
            self.assertEqual(scheduler.available_cover(direction), 1)
            self.assertEqual(scheduler.cover_totals[direction], 0)
            self.assertEqual(scheduler._reward_authorizations[direction], {})
