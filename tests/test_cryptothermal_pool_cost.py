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
