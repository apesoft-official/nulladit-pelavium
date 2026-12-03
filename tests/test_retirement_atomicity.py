"""Research-only tests for retirement batch state integrity."""
import unittest

from pelavium_v1 import AccumulatedPoolScheduler, DIRECTIONS, OPAQUE_ID_BYTES


class RetirementAtomicityTests(unittest.TestCase):
    def test_failed_second_cohort_leaves_entire_batch_unchanged(self):
        for failure in ("malformed", "exception"):
            with self.subTest(failure=failure):
                calls = 0

                def generator(size):
                    nonlocal calls
                    calls += 1
                    if calls == 6:
                        if failure == "exception":
                            raise RuntimeError("synthetic generator failure")
                        return b""
                    return (100 + calls).to_bytes(size, "big")

                scheduler = AccumulatedPoolScheduler(retirement_bytes=generator)
                tokens = [i.to_bytes(OPAQUE_ID_BYTES, "big") for i in (1, 2)]
                for token in tokens:
                    deadline = scheduler.enroll_registered_wallet(token, now=0)
                with self.assertRaises((ValueError, RuntimeError)):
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
                self.assertEqual(len(scheduler._retirement_members), 2)
                self.assertEqual(scheduler.retirements, cohorts)
                for direction in DIRECTIONS:
                    for token in tokens:
                        self.assertTrue(scheduler.participants[direction][token].retired)
                self.assertEqual(scheduler.retire_expired(now=deadline), [])

    def test_unexpired_participant_remains_unchanged(self):
        counter = iter(range(100, 110))
        scheduler = AccumulatedPoolScheduler(
            retirement_bytes=lambda n: next(counter).to_bytes(n, "big")
        )
        first, second = (i.to_bytes(OPAQUE_ID_BYTES, "big") for i in (1, 2))
        deadline = scheduler.enroll_registered_wallet(first, now=0)
        later = scheduler.enroll_registered_wallet(second, now=1)
        self.assertEqual(len(scheduler.retire_expired(now=deadline)), 1)
        for direction in DIRECTIONS:
            self.assertTrue(scheduler.participants[direction][first].retired)
            self.assertFalse(scheduler.participants[direction][second].retired)
            self.assertEqual(scheduler.participants[direction][second].coverage_deadline, later)
