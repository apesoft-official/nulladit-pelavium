"""Synthetic research only; fixed-rate cells and observable overflow."""
import unittest
from itertools import product
from test_invictavium_joint_observation import mutual_information


def model(capacity, expose_overflow):
    rows = []
    for cls, background in product(range(2), repeat=2):
        demand = 1 + cls + background
        overflow = max(0, demand - capacity)
        observation = (capacity, bool(overflow)) if expose_overflow else (capacity,)
        rows.append((cls, observation))
    return rows


class CapacityModel(unittest.TestCase):
    def test_fixed_cell_count_does_not_hide_overflow(self):
        self.assertAlmostEqual(mutual_information(model(2, False)), 0)
        self.assertAlmostEqual(mutual_information(model(2, True)), 0.31127812445913283)

    def test_capacity_covers_all_demands_in_toy_model(self):
        self.assertAlmostEqual(mutual_information(model(3, True)), 0)

    def test_no_claim_about_future_queue_observations(self):
        # Deferred demand becomes observable if the next slot emits only backlog.
        rows = [(x, (2, max(0, 1 + x + b - 2)))
                for x, b in product(range(2), repeat=2)]
        self.assertAlmostEqual(mutual_information(rows), mutual_information(model(2, True)))
