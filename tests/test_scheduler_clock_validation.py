"""Original NULLADIT research regression; no live traffic or crypto changes."""
import unittest
from copy import deepcopy

import pelavium_v1 as pool


class SchedulerClockValidationTests(unittest.TestCase):
    def test_invalid_clock_does_not_change_pool_state(self):
        invalid = (float("nan"), float("inf"), -float("inf"), True, "1", 10**1000)
        token = b"a" * pool.OPAQUE_ID_BYTES
        other = b"b" * pool.OPAQUE_ID_BYTES
        wire = b"x" * pool.CELL_BYTES
        for direction in pool.DIRECTIONS:
            scheduler = pool.AccumulatedPoolScheduler()
            scheduler.enroll_registered_wallet(token, now=0)
            for _ in range(3):
                scheduler.emit_real(direction, token, wire, now=1)
            def snapshot():
                return deepcopy((scheduler.participants, scheduler.events,
                                 scheduler.real_totals, scheduler.cover_totals,
                                 scheduler.retirements))
            before = snapshot()
            for clock in invalid:
                operations = (
                    lambda: scheduler.enroll_registered_wallet(other, now=clock),
                    lambda: scheduler.renew_eligibility(token, now=clock),
                    lambda: scheduler.retire_expired(now=clock),
                    lambda: scheduler.emit_real(direction, token, wire, now=clock),
                    lambda: scheduler.allocate_cover(direction, now=clock),
                )
                for index, operation in enumerate(operations):
                    with self.subTest(direction=direction, clock=repr(clock)[:30],
                                      operation=index):
                        with self.assertRaises(ValueError):
                            operation()
                        self.assertEqual(snapshot(), before)
            self.assertEqual(scheduler.available_cover(direction), 1)
            self.assertIsNotNone(scheduler.allocate_cover(direction, now=2))
            self.assertEqual(scheduler.cover_share(direction), .25)
        print("invalid scheduler clock operation cases", 60, flush=True)

    def test_finite_integer_and_float_clocks_remain_supported(self):
        scheduler = pool.AccumulatedPoolScheduler()
        token = b"c" * pool.OPAQUE_ID_BYTES
        scheduler.enroll_registered_wallet(token, now=0)
        for now in (1, 1.5, 2):
            scheduler.emit_real("outbound", token, b"x" * pool.CELL_BYTES, now=now)
        self.assertIsNotNone(scheduler.allocate_cover("outbound", now=2.5))
        self.assertEqual(scheduler.cover_share("outbound"), .25)
