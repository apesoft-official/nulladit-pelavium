"""RESEARCH ONLY — NOT DEPLOYED. Original NULLADIT expiry regressions.

No third-party code, real accounts, production keys or message data.
NODSEL: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
"""
import unittest

import pelavium_v1 as pool


class ExpiryBoundaryTest(unittest.TestCase):
    def test_unswept_expiry_rejects_admission_and_renewal_without_mutation(self):
        for offset in (0, 1):
            for direction in pool.DIRECTIONS:
                with self.subTest(offset=offset, direction=direction):
                    scheduler = pool.AccumulatedPoolScheduler(messaging_only=True)
                    token = bytes(32)
                    deadline = scheduler.enroll_registered_wallet(token, now=0)
                    now = deadline + offset
                    with self.assertRaisesRegex(ValueError, "must rotate"):
                        scheduler.emit_real(direction, token, bytes(pool.CELL_BYTES), now=now)
                    with self.assertRaisesRegex(ValueError, "must rotate"):
                        scheduler.renew_eligibility(token, now=now)
                    with self.assertRaisesRegex(ValueError, "must rotate"):
                        scheduler.enroll_registered_wallet(token, now=now)
                    for d in pool.DIRECTIONS:
                        state = scheduler.participants[d][token]
                        self.assertEqual(state.coverage_deadline, deadline)
                        self.assertFalse(state.retired)
                        self.assertEqual(state.real_cells, 0)
                        self.assertEqual(state.cover_cells, 0)
                        self.assertEqual(scheduler.real_totals[d], 0)
                        self.assertEqual(scheduler.cover_totals[d], 0)
                        self.assertEqual(scheduler.available_cover(d), 0)
                        self.assertFalse(scheduler.events[d])
                        self.assertFalse(scheduler._reward_authorizations[d])
                    self.assertFalse(scheduler.retirements)

    def test_before_deadline_and_new_token_can_continue_messaging(self):
        scheduler = pool.AccumulatedPoolScheduler(messaging_only=True)
        old, new = bytes(32), bytes([1]) * 32
        deadline = scheduler.enroll_registered_wallet(old, now=0)
        scheduler.emit_real("outbound", old, bytes(pool.CELL_BYTES), now=deadline - 1)
        renewed = scheduler.participants["outbound"][old].coverage_deadline
        self.assertGreater(renewed, deadline)
        self.assertEqual(scheduler.participants["inbound"][old].coverage_deadline, renewed)
        with self.assertRaisesRegex(ValueError, "must rotate"):
            scheduler.emit_real("inbound", old, bytes(pool.CELL_BYTES), now=renewed)
        self.assertEqual(len(scheduler.retire_expired(now=renewed)), 1)
        self.assertTrue(scheduler.participants["outbound"][old].retired)
        scheduler.enroll_registered_wallet(new, now=renewed)
        for _ in range(3):
            scheduler.emit_real("inbound", new, bytes(pool.CELL_BYTES), now=renewed)
        cover = scheduler.allocate_cover("inbound", now=renewed)
        self.assertIsNotNone(cover)
        self.assertIsNone(cover.cover_authorization)
        self.assertEqual(scheduler.cover_share("inbound"), .25)
