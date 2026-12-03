"""RESEARCH ONLY — NOT DEPLOYED. Original NULLADIT synthetic regression.
NODSEL: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
"""
import unittest

from pelavium_v1 import AccumulatedPoolScheduler, DIRECTIONS, OPAQUE_ID_BYTES


def opaque(value):
    return value.to_bytes(OPAQUE_ID_BYTES, "big")


class RetirementRecordIntegrityTest(unittest.TestCase):
    def test_historical_member_collision_does_not_change_records(self):
        for duplicate in range(101, 105):
            with self.subTest(duplicate=duplicate):
                values = iter([101, 102, 103, 104, 200, duplicate,
                               301, 302, 303, 304, 400])
                scheduler = AccumulatedPoolScheduler(
                    messaging_only=True,
                    retirement_bytes=lambda size: next(values).to_bytes(size, "big"),
                )
                first, second = opaque(1), opaque(2)
                deadline = scheduler.enroll_registered_wallet(first, now=0)
                second_deadline = scheduler.enroll_registered_wallet(second, now=1)
                original, = scheduler.retire_expired(now=deadline)
                original_records = dict(scheduler._retirement_members)
                with self.assertRaisesRegex(ValueError, "repeated an identity"):
                    scheduler.retire_expired(now=second_deadline)
                self.assertEqual(scheduler.retirements, [original])
                self.assertEqual(scheduler._retirement_members, original_records)
                for direction in DIRECTIONS:
                    self.assertTrue(scheduler.participants[direction][first].retired)
                    self.assertFalse(scheduler.participants[direction][second].retired)
                    self.assertEqual(scheduler.real_totals[direction], 0)
                    self.assertEqual(scheduler.cover_totals[direction], 0)
                    self.assertFalse(scheduler._reward_authorizations[direction])
                subsequent, = scheduler.retire_expired(now=second_deadline)
                self.assertTrue(set(original_records[original.commitment]).isdisjoint(
                    scheduler._retirement_members[subsequent.commitment]))
                self.assertEqual(len(scheduler.retirements), 2)
                self.assertEqual(scheduler.retire_expired(now=second_deadline), [])
