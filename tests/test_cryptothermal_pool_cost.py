"""Synthetic aggregate cost-accounting experiment; no transport or reward changes."""
import random
import unittest
from fractions import Fraction
from dataclasses import dataclass

import pelavium_v1 as pool


@dataclass
class AggregateByteCost:
    genuine_bytes: int = 0
    cover_bytes: int = 0
    genuine_cells: int = 0
    cover_cells: int = 0

    def observe(self, cell):
        # Synthetic test boundary only. Never store identities or cell contents.
        size = len(cell.serialized())
        if size != pool.CELL_BYTES:
            raise ValueError("Unexpected serialized cell size")
        if cell.synthetic:
            self.cover_bytes += size
            self.cover_cells += 1
        else:
            self.genuine_bytes += size
            self.genuine_cells += 1

    def bytes_per_genuine(self):
        if not self.genuine_cells:
            return None
        return Fraction(self.genuine_bytes + self.cover_bytes, self.genuine_cells)


def run_workload(count, direction, accounting):
    # Seeded fixture data, not cryptographic randomness.
    rng = random.Random(42)
    auth = iter(range(1, count + 1))
    scheduler = pool.AccumulatedPoolScheduler(
        random_sources={"outbound": random.Random(1), "inbound": random.Random(2)},
        random_bytes=rng.randbytes,
        authorization_bytes=lambda n: next(auth).to_bytes(n, "big"),
    )
    tokens = [i.to_bytes(pool.OPAQUE_ID_BYTES, "big") for i in range(1, 5)]
    for token in tokens:
        scheduler.enroll_registered_wallet(token, now=0)
    # Return only synthetic test trace lengths and aggregate values.
    lengths = []
    for i in range(count):
        cell = scheduler.emit_real(direction, tokens[i % len(tokens)],
                                   rng.randbytes(pool.CELL_BYTES), now=1)
        lengths.append(len(cell.serialized()))
        if accounting is not None:
            accounting.observe(cell)
    for _ in range(count // 3):
        cell = scheduler.allocate_cover(direction, now=2)
        assert cell is not None
        lengths.append(len(cell.serialized()))
        if accounting is not None:
            accounting.observe(cell)
    assert scheduler.allocate_cover(direction, now=3) is None
    return lengths, scheduler.cover_share(direction)


class CryptothermalPoolCostTest(unittest.TestCase):
    def test_empty_average(self):
        self.assertIsNone(AggregateByteCost().bytes_per_genuine())

    def test_matched_workloads(self):
        for direction in pool.DIRECTIONS:
            for count in (12, 120, 180):
                with self.subTest(direction=direction, count=count):
                    baseline = run_workload(count, direction, None)
                    accounting = AggregateByteCost()
                    measured = run_workload(count, direction, accounting)
                    self.assertEqual(baseline, measured)
                    self.assertEqual(measured[1], 0.25)
                    self.assertEqual(accounting.genuine_cells, count)
                    self.assertEqual(accounting.cover_cells, count // 3)
                    self.assertEqual(accounting.genuine_bytes, count * pool.CELL_BYTES)
                    self.assertEqual(accounting.cover_bytes, count // 3 * pool.CELL_BYTES)
                    self.assertEqual(accounting.bytes_per_genuine(),
                                     Fraction(4 * pool.CELL_BYTES, 3))
                    print("aggregate synthetic cost", direction, count,
                          accounting.genuine_bytes, accounting.cover_bytes,
                          str(accounting.bytes_per_genuine()), flush=True)


    def test_partial_and_delayed_budget(self):
        for direction in pool.DIRECTIONS:
            for count in (1, 2, 3, 4, 5, 17, 179, 180):
                with self.subTest(direction=direction, count=count):
                    scheduler = pool.AccumulatedPoolScheduler()
                    token = (1).to_bytes(pool.OPAQUE_ID_BYTES, "big")
                    scheduler.enroll_registered_wallet(token, now=0)
                    accounting = AggregateByteCost()
                    for _ in range(count):
                        accounting.observe(scheduler.emit_real(
                            direction, token, b"r" * pool.CELL_BYTES, now=1))
                    self.assertEqual(accounting.bytes_per_genuine(), pool.CELL_BYTES)
                    self.assertEqual(scheduler.available_cover(direction), count // 3)
                    self.assertEqual(scheduler.cover_share(direction), 0)
                    for _ in range(count // 3):
                        accounting.observe(scheduler.allocate_cover(direction, now=62))
                    self.assertEqual(scheduler.available_cover(direction), 0)
                    self.assertIsNone(scheduler.allocate_cover(direction, now=62))
                    self.assertEqual(accounting.bytes_per_genuine(),
                        Fraction((count + count // 3) * pool.CELL_BYTES, count))
                    self.assertLessEqual(scheduler.cover_share(direction), 0.25)
            print("partial and delayed budget cases", direction, 8, flush=True)

    def test_uneven_workload_and_direction_isolation(self):
        for counts in ((117, 1, 1, 1), (30, 30, 30, 30), (120, 0, 0, 0)):
            scheduler = pool.AccumulatedPoolScheduler()
            tokens = [i.to_bytes(pool.OPAQUE_ID_BYTES, "big") for i in range(1, 5)]
            for token in tokens:
                scheduler.enroll_registered_wallet(token, now=0)
            accounting = AggregateByteCost()
            for token, count in zip(tokens, counts):
                for _ in range(count):
                    accounting.observe(scheduler.emit_real(
                        "outbound", token, b"r" * pool.CELL_BYTES, now=1))
            self.assertEqual(scheduler.available_cover("inbound"), 0)
            self.assertIsNone(scheduler.allocate_cover("inbound", now=2))
            for _ in range(40):
                accounting.observe(scheduler.allocate_cover("outbound", now=2))
            self.assertEqual(accounting.genuine_bytes, 491520)
            self.assertEqual(accounting.cover_bytes, 163840)
            self.assertEqual(accounting.bytes_per_genuine(), Fraction(16384, 3))
            self.assertEqual(scheduler.cover_share("outbound"), .25)
            self.assertEqual(scheduler.real_totals["inbound"], 0)
            self.assertEqual(scheduler.cover_totals["inbound"], 0)
        print("uneven workload accounting cases", 3, flush=True)

    def test_resource_rejection_not_counted(self):
        for direction in pool.DIRECTIONS:
            scheduler = pool.AccumulatedPoolScheduler()
            token = (1).to_bytes(pool.OPAQUE_ID_BYTES, "big")
            scheduler.enroll_registered_wallet(token, now=0)
            accounting = AggregateByteCost()
            for _ in range(pool.MAX_CELLS_PER_DIRECTION_WINDOW):
                accounting.observe(scheduler.emit_real(
                    direction, token, b"r" * pool.CELL_BYTES, now=1))
            before = (accounting.genuine_bytes, accounting.cover_bytes)
            with self.assertRaises(OverflowError):
                accounting.observe(scheduler.emit_real(
                    direction, token, b"r" * pool.CELL_BYTES, now=1))
            with self.assertRaises(OverflowError):
                accounting.observe(scheduler.allocate_cover(direction, now=1))
            self.assertEqual(before, (accounting.genuine_bytes, accounting.cover_bytes))
            self.assertEqual(scheduler.available_cover(direction), 80)
            for _ in range(80):
                accounting.observe(scheduler.allocate_cover(direction, now=62))
            self.assertEqual(accounting.genuine_bytes, 983040)
            self.assertEqual(accounting.cover_bytes, 327680)
            self.assertEqual(accounting.bytes_per_genuine(), Fraction(16384, 3))
        print("resource-bound accounting cases", 2, flush=True)

    def test_aggregate_state_contains_only_counters(self):
        accounting = AggregateByteCost()
        run_workload(12, "outbound", accounting)
        self.assertEqual(set(vars(accounting)),
                         {"genuine_bytes", "cover_bytes", "genuine_cells", "cover_cells"})
        self.assertTrue(all(type(value) is int for value in vars(accounting).values()))
