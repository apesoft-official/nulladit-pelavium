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
