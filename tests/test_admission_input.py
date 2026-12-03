"""Original NULLADIT scheduler input-validation regressions (synthetic only)."""
import unittest

import pelavium_v1 as pool


class AdmissionInputTests(unittest.TestCase):
    def snapshot(self, scheduler):
        return (
            tuple((d, tuple(scheduler.events[d]), scheduler.real_totals[d],
                   scheduler.cover_totals[d],
                   tuple((k, v.coverage_deadline, v.retired,
                          v.real_cells, v.cover_cells)
                         for k, v in scheduler.participants[d].items()))
                  for d in pool.DIRECTIONS),
            tuple(scheduler.retirements),
        )

    def test_invalid_direction_does_not_modify_admission_state(self):
        scheduler = pool.AccumulatedPoolScheduler()
        token = bytes(pool.OPAQUE_ID_BYTES)
        scheduler.enroll_registered_wallet(token, now=0)
        for d in pool.DIRECTIONS:
            scheduler.emit_real(d, token, bytes(pool.CELL_BYTES), now=10)
        before = self.snapshot(scheduler)
        for direction in (None, "", "sideways", [], {}, 1, b"inbound"):
            with self.subTest(direction=direction):
                with self.assertRaisesRegex(ValueError, "Unknown pool direction"):
                    scheduler.emit_real(direction, token, bytes(pool.CELL_BYTES), now=11)
                self.assertEqual(self.snapshot(scheduler), before)

    def test_invalid_clock_precedes_participant_lookup(self):
        scheduler = pool.AccumulatedPoolScheduler()
        token = bytes(pool.OPAQUE_ID_BYTES)
        missing = b"m" * pool.OPAQUE_ID_BYTES
        scheduler.enroll_registered_wallet(token, now=0)
        for direction in pool.DIRECTIONS:
            scheduler.emit_real(direction, token, bytes(pool.CELL_BYTES), now=10)
            before = self.snapshot(scheduler)
            for clock, error in ((float("nan"), "Invalid scheduler clock"),
                                 (float("inf"), "Invalid scheduler clock"),
                                 (True, "Invalid scheduler clock"),
                                 (9, "clock moved backwards")):
                with self.subTest(direction=direction, clock=clock):
                    with self.assertRaisesRegex(ValueError, error):
                        scheduler.emit_real(direction, missing, bytes(pool.CELL_BYTES), now=clock)
                    self.assertEqual(self.snapshot(scheduler), before)
            with self.assertRaisesRegex(ValueError, "not registered"):
                scheduler.emit_real(direction, missing, bytes(pool.CELL_BYTES), now=11)
            self.assertEqual(self.snapshot(scheduler), before)
