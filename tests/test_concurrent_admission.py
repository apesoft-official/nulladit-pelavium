"""Original NULLADIT synthetic single-process scheduler concurrency tests."""
import unittest
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
import time

import pelavium_v1 as pool


class ConcurrentAdmissionTests(unittest.TestCase):
    def test_competing_cover_allocations_preserve_credit_cap(self):
        for direction in pool.DIRECTIONS:
            with self.subTest(direction=direction):
                workers = 8
                start = Barrier(workers)
                def slow_cell(size):
                    time.sleep(0.015)
                    return bytes(size)
                scheduler = pool.AccumulatedPoolScheduler(random_bytes=slow_cell)
                token = b"a" * pool.OPAQUE_ID_BYTES
                scheduler.enroll_registered_wallet(token, now=0)
                for _ in range(3):
                    scheduler.emit_real(direction, token, bytes(pool.CELL_BYTES), now=1)
                def allocate():
                    start.wait(timeout=5)
                    return scheduler.allocate_cover(direction, now=2)
                with ThreadPoolExecutor(max_workers=workers) as executor:
                    results = list(executor.map(lambda _: allocate(), range(workers)))
                self.assertEqual(sum(cell is not None for cell in results), 1)
                self.assertEqual(scheduler.real_totals[direction], 3)
                self.assertEqual(scheduler.cover_totals[direction], 1)
                self.assertEqual(scheduler.cover_share(direction), .25)
                self.assertEqual(len(scheduler.events[direction]), 4)

    def test_competing_real_admissions_preserve_window_capacity(self):
        for direction in pool.DIRECTIONS:
            with self.subTest(direction=direction):
                workers = 8
                start = Barrier(workers)
                scheduler = pool.AccumulatedPoolScheduler()
                token = b"b" * pool.OPAQUE_ID_BYTES
                scheduler.enroll_registered_wallet(token, now=0)
                for _ in range(pool.MAX_CELLS_PER_DIRECTION_WINDOW - 1):
                    scheduler.emit_real(direction, token, bytes(pool.CELL_BYTES), now=1)
                def emit():
                    start.wait(timeout=5)
                    try:
                        scheduler.emit_real(direction, token, bytes(pool.CELL_BYTES), now=2)
                        return True
                    except OverflowError:
                        return False
                with ThreadPoolExecutor(max_workers=workers) as executor:
                    results = list(executor.map(lambda _: emit(), range(workers)))
                self.assertEqual(sum(results), 1)
                self.assertEqual(len(scheduler.events[direction]), pool.MAX_CELLS_PER_DIRECTION_WINDOW)
                self.assertEqual(scheduler.real_totals[direction], pool.MAX_CELLS_PER_DIRECTION_WINDOW)
                self.assertEqual(scheduler.cover_totals[direction], 0)
