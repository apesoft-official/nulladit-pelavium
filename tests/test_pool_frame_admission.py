"""Research-only opaque-cell admission boundary; no production transport."""
import unittest
import pelavium_v1 as pool


class PoolFrameAdmissionTest(unittest.TestCase):
    def test_noncanonical_input_never_partially_admitted(self):
        for direction in pool.DIRECTIONS:
            scheduler = pool.AccumulatedPoolScheduler()
            token = bytes([1]) * pool.OPAQUE_ID_BYTES
            scheduler.enroll_registered_wallet(token, now=0)
            state = scheduler.participants[direction][token]
            before = (state.real_cells, state.cover_cells, state.coverage_deadline,
                      tuple(scheduler.events[direction]), scheduler.available_cover(direction))
            for length in (0, 1, pool.CELL_BYTES - 1, pool.CELL_BYTES + 1,
                           2 * pool.CELL_BYTES, 3 * pool.CELL_BYTES):
                with self.subTest(direction=direction, length=length):
                    with self.assertRaises(ValueError):
                        scheduler.emit_real(direction, token, bytes(length), now=1)
                    self.assertEqual(before, (state.real_cells, state.cover_cells,
                        state.coverage_deadline, tuple(scheduler.events[direction]),
                        scheduler.available_cover(direction)))
            with self.assertRaises(ValueError):
                scheduler.emit_real(direction, token, bytearray(pool.CELL_BYTES), now=1)
            self.assertEqual(scheduler.real_totals[direction], 0)
            self.assertEqual(scheduler.cover_totals[direction], 0)
            self.assertEqual(len(scheduler.events[direction]), 0)
            for _ in range(3):
                frame = bytes(pool.CELL_BYTES)
                accepted = scheduler.emit_real(direction, token, frame, now=2)
                self.assertEqual(accepted.serialized(), frame)
            cover = scheduler.allocate_cover(direction, now=3)
            self.assertEqual(len(cover.serialized()), pool.CELL_BYTES)
            self.assertEqual(scheduler.cover_share(direction), .25)
        print("frame admission: 12 noncanonical sizes, 2 invalid types, 6 valid cells, 2 cover cells", flush=True)

    def test_multiple_cells_are_not_a_message_transport(self):
        scheduler = pool.AccumulatedPoolScheduler()
        token = bytes([2]) * pool.OPAQUE_ID_BYTES
        scheduler.enroll_registered_wallet(token, now=0)
        # Deliberately opaque synthetic cells, not encrypted messages or fragments.
        cell = bytes(pool.CELL_BYTES)
        with self.assertRaises(ValueError):
            scheduler.emit_real("outbound", token, cell + cell, now=1)
        self.assertEqual(scheduler.real_totals["outbound"], 0)
        for _ in range(2):
            scheduler.emit_real("outbound", token, cell, now=2)
        self.assertEqual(scheduler.real_totals["outbound"], 2)
        self.assertEqual(scheduler.available_cover("outbound"), 0)
        # This boundary counts cells, not messages; it must not be cited as
        # fragment authentication, atomic reassembly, or delivery evidence.
        self.assertFalse(pool.production_ready())


    def test_full_window_does_not_renew_eligibility(self):
        for direction in pool.DIRECTIONS:
            with self.subTest(direction=direction):
                scheduler = pool.AccumulatedPoolScheduler()
                token = bytes([3]) * pool.OPAQUE_ID_BYTES
                scheduler.enroll_registered_wallet(token, now=0)
                cell = bytes(pool.CELL_BYTES)
                for _ in range(pool.MAX_CELLS_PER_DIRECTION_WINDOW):
                    scheduler.emit_real(direction, token, cell, now=1)

                def snapshot():
                    return tuple(
                        (scheduler.participants[d][token].coverage_deadline,
                         scheduler.participants[d][token].real_cells,
                         scheduler.participants[d][token].cover_cells,
                         scheduler.real_totals[d], scheduler.cover_totals[d],
                         scheduler.available_cover(d), tuple(scheduler.events[d]))
                        for d in pool.DIRECTIONS
                    )

                before = snapshot()
                for now in (2, 30, 60):
                    with self.assertRaises(OverflowError):
                        scheduler.emit_real(direction, token, cell, now=now)
                    self.assertEqual(snapshot(), before)
                scheduler.emit_real(direction, token, cell, now=61)
                self.assertEqual(scheduler.real_totals[direction],
                                 pool.MAX_CELLS_PER_DIRECTION_WINDOW + 1)
                self.assertEqual(len(scheduler.events[direction]), 1)
                for d, old in zip(pool.DIRECTIONS, before):
                    self.assertGreater(scheduler.participants[d][token].coverage_deadline,
                                       old[0])
                self.assertLessEqual(scheduler.cover_share(direction), .25)
        print("capacity boundary: six rejected admissions leave both directions unchanged", flush=True)

    def test_retired_token_does_not_reserve_capacity(self):
        scheduler = pool.AccumulatedPoolScheduler()
        token = bytes([4]) * pool.OPAQUE_ID_BYTES
        deadline = scheduler.enroll_registered_wallet(token, now=0)
        scheduler.retire_expired(now=deadline)
        for direction in pool.DIRECTIONS:
            with self.assertRaises(ValueError):
                scheduler.emit_real(direction, token, bytes(pool.CELL_BYTES),
                                    now=deadline + 1)
            self.assertEqual(tuple(scheduler.events[direction]), ())
            self.assertEqual(scheduler.real_totals[direction], 0)
            self.assertEqual(scheduler.participants[direction][token].coverage_deadline,
                             deadline)
            self.assertEqual(scheduler.available_cover(direction), 0)
        print("retired registration rejected in both directions without reservation", flush=True)
