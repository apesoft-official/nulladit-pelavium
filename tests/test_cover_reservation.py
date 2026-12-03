"""Original NULLADIT isolated scheduler admission regressions."""
import unittest
from copy import deepcopy

import pelavium_v1 as pool


class CoverReservationTests(unittest.TestCase):
    def test_invalid_cover_generator_does_not_reserve_window(self):
        for direction in pool.DIRECTIONS:
            for now in (2, 61):
                scheduler = pool.AccumulatedPoolScheduler()
                token = b"a" * pool.OPAQUE_ID_BYTES
                scheduler.enroll_registered_wallet(token, now=0)
                for _ in range(6):
                    scheduler.emit_real(direction, token, bytes(pool.CELL_BYTES), now=1)
                scheduler.authorization_bytes = lambda size: b"a" * size
                scheduler.allocate_cover(direction, now=1)
                def snapshot():
                    return deepcopy((scheduler.events, scheduler.participants,
                                     scheduler.real_totals, scheduler.cover_totals,
                                     scheduler._reward_authorizations))
                before = snapshot()
                for invalid_wire, invalid_auth in (
                    (b"", b"b" * pool.OPAQUE_ID_BYTES),
                    (bytearray(pool.CELL_BYTES), b"b" * pool.OPAQUE_ID_BYTES),
                    (bytes(pool.CELL_BYTES), b""),
                    (bytes(pool.CELL_BYTES), b"a" * pool.OPAQUE_ID_BYTES),
                ):
                    with self.subTest(direction=direction, now=now,
                                      wire_type=type(invalid_wire), auth=invalid_auth):
                        scheduler.random_bytes = lambda size: invalid_wire
                        scheduler.authorization_bytes = lambda size: invalid_auth
                        with self.assertRaises(ValueError):
                            scheduler.allocate_cover(direction, now=now)
                        self.assertEqual(snapshot(), before)
                scheduler.random_bytes = bytes
                scheduler.authorization_bytes = lambda size: b"b" * size
                self.assertIsNotNone(scheduler.allocate_cover(direction, now=now))
                self.assertEqual(scheduler.cover_share(direction), .25)
                self.assertEqual(len(scheduler.events[direction]), 8 if now == 2 else 1)
        print("cover generator: 16 rejected admissions preserve window and counters", flush=True)

    def test_full_window_does_not_call_cover_generators(self):
        for direction in pool.DIRECTIONS:
            def unexpected(size):
                self.fail("full capacity must not generate a cover cell")
            scheduler = pool.AccumulatedPoolScheduler(random_bytes=unexpected,
                                                       authorization_bytes=unexpected)
            token = b"b" * pool.OPAQUE_ID_BYTES
            scheduler.enroll_registered_wallet(token, now=0)
            for _ in range(pool.MAX_CELLS_PER_DIRECTION_WINDOW):
                scheduler.emit_real(direction, token, bytes(pool.CELL_BYTES), now=1)
            before = tuple(scheduler.events[direction])
            with self.assertRaises(OverflowError):
                scheduler.allocate_cover(direction, now=2)
            self.assertEqual(tuple(scheduler.events[direction]), before)
            self.assertEqual(scheduler.cover_totals[direction], 0)
        print("full-window cover admission: two directions rejected before generation", flush=True)
