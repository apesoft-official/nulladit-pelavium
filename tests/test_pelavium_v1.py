import random
import unittest

import pelavium_v1 as pool


class PelaviumV1Test(unittest.TestCase):
    def scheduler(self):
        return pool.DirectionalScheduler(
            random_sources={
                "outbound": random.Random(1001),
                "inbound": random.Random(2002),
            },
            random_bytes=lambda size: b"s" * size,
        )

    def test_expected_quarter_cover_is_independent_by_direction(self):
        scheduler = self.scheduler()
        real = b"r" * pool.CELL_BYTES
        counts = {}
        decisions = {}
        for direction in pool.DIRECTIONS:
            values = []
            for index in range(100_000):
                # Move each event outside the resource-accounting window; this
                # test measures probability, while a separate test proves caps.
                cell = scheduler.schedule(direction, real, now=index * 61)
                values.append(cell.synthetic)
            decisions[direction] = values
            counts[direction] = sum(values) / len(values)
            self.assertAlmostEqual(counts[direction], 0.25, delta=0.01)
        agreement = sum(a == b for a, b in zip(
            decisions["outbound"], decisions["inbound"]
        )) / len(decisions["outbound"])
        self.assertAlmostEqual(agreement, 0.625, delta=0.01)

    def test_real_and_cover_cells_have_identical_wire_length_and_no_label(self):
        scheduler = self.scheduler()
        real = b"r" * pool.CELL_BYTES
        cells = [scheduler.schedule("outbound", real, now=index * 61) for index in range(50)]
        self.assertIn(True, {cell.synthetic for cell in cells})
        self.assertIn(False, {cell.synthetic for cell in cells})
        for cell in cells:
            self.assertEqual(len(cell.serialized()), pool.CELL_BYTES)
            self.assertIsInstance(cell.serialized(), bytes)

    def test_real_payload_must_be_padded_before_pool_and_cover_never_consumes_it(self):
        scheduler = self.scheduler()
        with self.assertRaises(ValueError):
            scheduler.schedule("outbound", b"short", now=0)
        for index in range(100):
            cell = scheduler.schedule("inbound", b"r" * pool.CELL_BYTES, now=index * 61)
            self.assertEqual(cell.synthetic, not cell.consumed_real)

    def test_direction_budget_and_unknown_direction_fail_closed(self):
        scheduler = self.scheduler()
        real = b"r" * pool.CELL_BYTES
        for _ in range(pool.MAX_CELLS_PER_DIRECTION_WINDOW):
            scheduler.schedule("outbound", real, now=1)
        with self.assertRaises(OverflowError):
            scheduler.schedule("outbound", real, now=1)
        with self.assertRaises(ValueError):
            scheduler.schedule("sideways", real, now=100)

    def test_synthetic_work_is_not_production_or_reward_evidence(self):
        self.assertFalse(pool.production_ready())


if __name__ == "__main__":
    unittest.main()
