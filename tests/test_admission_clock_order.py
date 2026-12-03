"""Original NULLADIT synthetic scheduler admission clock regression."""
import unittest

import pelavium_v1 as pool


class AdmissionClockOrderTests(unittest.TestCase):
    def test_backward_admission_rejected_without_state_change(self):
        for direction in pool.DIRECTIONS:
            with self.subTest(direction=direction):
                scheduler = pool.AccumulatedPoolScheduler()
                token = b"a" * pool.OPAQUE_ID_BYTES
                scheduler.enroll_registered_wallet(token, now=0)
                for _ in range(3):
                    scheduler.emit_real(direction, token, bytes(pool.CELL_BYTES), now=10)
                def snapshot():
                    return (
                        tuple(scheduler.events[direction]),
                        scheduler.real_totals[direction],
                        scheduler.cover_totals[direction],
                        tuple(
                            (scheduler.participants[d][token].coverage_deadline,
                             scheduler.participants[d][token].retired,
                             scheduler.participants[d][token].real_cells,
                             scheduler.participants[d][token].cover_cells)
                            for d in pool.DIRECTIONS
                        ),
                        tuple(scheduler.retirements),
                    )
                before = snapshot()
                with self.assertRaisesRegex(ValueError, "clock moved backwards"):
                    scheduler.emit_real(direction, token, bytes(pool.CELL_BYTES), now=9)
                self.assertEqual(snapshot(), before)
                with self.assertRaisesRegex(ValueError, "clock moved backwards"):
                    scheduler.allocate_cover(direction, now=9)
                self.assertEqual(snapshot(), before)
                self.assertIsNotNone(scheduler.allocate_cover(direction, now=10))
                self.assertEqual(scheduler.cover_share(direction), .25)

    def test_window_boundary_and_equal_timestamps(self):
        for direction in pool.DIRECTIONS:
            with self.subTest(direction=direction):
                scheduler = pool.AccumulatedPoolScheduler()
                token = b"b" * pool.OPAQUE_ID_BYTES
                scheduler.enroll_registered_wallet(token, now=0)
                for _ in range(pool.MAX_CELLS_PER_DIRECTION_WINDOW):
                    scheduler.emit_real(direction, token, bytes(pool.CELL_BYTES), now=10)
                with self.assertRaises(OverflowError):
                    scheduler.emit_real(direction, token, bytes(pool.CELL_BYTES),
                                        now=10 + pool.WINDOW_SECONDS - 1)
                scheduler.emit_real(direction, token, bytes(pool.CELL_BYTES),
                                    now=10 + pool.WINDOW_SECONDS)
                self.assertEqual(list(scheduler.events[direction]),
                                 [10 + pool.WINDOW_SECONDS])
