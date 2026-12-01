"""Research only: synthetic evidence batch occupancy, not cryptography."""
import unittest
from itertools import product
from test_invictavium_joint_observation import mutual_information


def evidence_schedule(fixed=False, expose_overflow=False, capacity=1):
    rows = []
    for event_window, background0, background1 in product(range(2), repeat=3):
        loads = (background0 + (event_window == 0),
                 background1 + (event_window == 1))
        published = (1, 1) if fixed else tuple(int(n > 0) for n in loads)
        if expose_overflow:
            published += tuple(int(n > capacity) for n in loads)
        rows.append((event_window, published))
    return rows


class EvidenceSchedulePrivacyTests(unittest.TestCase):
    def test_event_driven_schedule_leaks(self):
        self.assertAlmostEqual(mutual_information(evidence_schedule()), 0.5)

    def test_fixed_schedule_hides_event_in_model(self):
        self.assertAlmostEqual(mutual_information(evidence_schedule(fixed=True)), 0)

    def test_overflow_can_restore_leakage(self):
        self.assertAlmostEqual(mutual_information(evidence_schedule(fixed=True, expose_overflow=True)), 0.5)

    def test_capacity_two_eliminates_modeled_overflow(self):
        self.assertAlmostEqual(mutual_information(evidence_schedule(fixed=True, expose_overflow=True, capacity=2)), 0)
