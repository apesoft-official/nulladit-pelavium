"""RESEARCH ONLY — NOT DEPLOYED. Original NULLADIT synthetic regression.
NODSEL: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
"""
import unittest

from pelavium_v1 import AccumulatedPoolScheduler, DIRECTIONS, CELL_BYTES, OPAQUE_ID_BYTES


def opaque(value):
    return value.to_bytes(OPAQUE_ID_BYTES, "big")


class RetirementEnrollmentIntegrityTest(unittest.TestCase):
    def test_historical_decoy_cannot_be_enrolled_as_new_participant(self):
        for member in range(101, 105):
            with self.subTest(member=member):
                values = iter([101, 102, 103, 104, 200])
                scheduler = AccumulatedPoolScheduler(
                    messaging_only=True,
                    retirement_bytes=lambda size: next(values).to_bytes(size, "big"),
                )
                old = opaque(1)
                deadline = scheduler.enroll_registered_wallet(old, now=0)
                cohort, = scheduler.retire_expired(now=deadline)
                records = dict(scheduler._retirement_members)
                with self.assertRaisesRegex(ValueError, "recorded retirement identity"):
                    scheduler.enroll_registered_wallet(opaque(member), now=deadline)
                self.assertEqual(scheduler.retirements, [cohort])
                self.assertEqual(scheduler._retirement_members, records)
                for direction in DIRECTIONS:
                    self.assertEqual(set(scheduler.participants[direction]), {old})
                    self.assertTrue(scheduler.participants[direction][old].retired)
                    self.assertEqual(scheduler.real_totals[direction], 0)
                    self.assertEqual(scheduler.cover_totals[direction], 0)
                    self.assertFalse(scheduler.events[direction])
                    self.assertFalse(scheduler._reward_authorizations[direction])
                with self.assertRaisesRegex(ValueError, "must rotate"):
                    scheduler.enroll_registered_wallet(old, now=deadline)
                fresh = opaque(500)
                new_deadline = scheduler.enroll_registered_wallet(fresh, now=deadline)
                self.assertGreaterEqual(scheduler.enroll_registered_wallet(fresh, now=deadline + 1),
                                        new_deadline)
                for direction in DIRECTIONS:
                    for _ in range(3):
                        scheduler.emit_real(direction, fresh, bytes(CELL_BYTES), now=deadline + 1)
                    cover = scheduler.allocate_cover(direction, now=deadline + 1)
                    self.assertIsNotNone(cover)
                    self.assertIsNone(cover.cover_authorization)
                    self.assertEqual(scheduler.cover_share(direction), 0.25)
                self.assertEqual(scheduler._retirement_members, records)
