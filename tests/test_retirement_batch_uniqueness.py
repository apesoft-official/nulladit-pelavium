"""Research-only retirement batch identity uniqueness regression."""
import unittest

from pelavium_v1 import AccumulatedPoolScheduler, DIRECTIONS, OPAQUE_ID_BYTES


class RetirementBatchUniquenessTests(unittest.TestCase):
    def test_duplicate_identity_in_batch_rejects_all_retirements(self):
        for duplicate in (101, 102, 103, 104):
            with self.subTest(duplicate=duplicate):
                values = iter([101, 102, 103, 104, 200, duplicate,
                               *range(301, 311)])
                scheduler = AccumulatedPoolScheduler(
                    retirement_bytes=lambda size: next(values).to_bytes(size, "big")
                )
                tokens = [i.to_bytes(OPAQUE_ID_BYTES, "big") for i in (1, 2)]
                for token in tokens:
                    deadline = scheduler.enroll_registered_wallet(token, now=0)
                with self.assertRaisesRegex(ValueError, "repeated an identity"):
                    scheduler.retire_expired(now=deadline)
                self.assertEqual(scheduler.retirements, [])
                self.assertEqual(scheduler._retirement_members, {})
                for direction in DIRECTIONS:
                    for token in tokens:
                        self.assertFalse(scheduler.participants[direction][token].retired)
                        self.assertEqual(scheduler.participants[direction][token].coverage_deadline, deadline)
                    self.assertEqual(scheduler.real_totals[direction], 0)
                    self.assertEqual(scheduler.cover_totals[direction], 0)

                cohorts = scheduler.retire_expired(now=deadline)
                self.assertEqual(len(cohorts), 2)
                first, second = [set(scheduler._retirement_members[c.commitment])
                                 for c in cohorts]
                self.assertEqual(len(first), 5)
                self.assertEqual(len(second), 5)
                self.assertTrue(first.isdisjoint(second))
                self.assertEqual(scheduler.retire_expired(now=deadline), [])
