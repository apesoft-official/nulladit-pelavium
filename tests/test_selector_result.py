"""Synthetic fixture selector contract regression; no live data or cryptography."""
import random
import unittest

from pelavium_v1 import AccumulatedPoolScheduler, CELL_BYTES, DIRECTIONS


class FixedChoice:
    def __init__(self, value):
        self.value = value

    def choice(self, offered):
        return self.value


class SelectorResultTests(unittest.TestCase):
    def test_bad_selector_results_leave_admission_unchanged(self):
        a, b, missing = (bytes([i]) * 32 for i in (1, 2, 3))
        for direction in DIRECTIONS:
            for invalid in (missing, None, [], b"short", bytearray(a)):
                with self.subTest(direction=direction, invalid=repr(invalid)):
                    choice = FixedChoice(invalid)
                    calls = []
                    def wire(size):
                        calls.append(size)
                        return bytes(size)
                    scheduler = AccumulatedPoolScheduler(
                        random_sources={d: choice if d == direction else random.Random(1)
                                        for d in DIRECTIONS},
                        random_bytes=wire,
                    )
                    scheduler.enroll_registered_wallet(a, now=0)
                    scheduler.enroll_registered_wallet(b, now=0)
                    for i in range(3):
                        scheduler.emit_real(direction, a, bytes(CELL_BYTES), now=i)
                    before = tuple(scheduler.events[direction])
                    with self.assertRaises(ValueError):
                        scheduler.allocate_cover(direction, now=3)
                    self.assertEqual(tuple(scheduler.events[direction]), before)
                    self.assertEqual(scheduler.cover_totals[direction], 0)
                    self.assertEqual(scheduler.available_cover(direction), 1)
                    self.assertEqual(calls, [])
                    choice.value = b
                    self.assertEqual(scheduler.allocate_cover(direction, now=3).participant_token, b)
                    self.assertEqual(scheduler.available_cover(direction), 0)

    def test_callback_cannot_mutate_offered_sequence(self):
        class MutatingChoice:
            def choice(self, offered):
                offered.append(bytes(32))
                return offered[-1]
        token = b"x" * 32
        scheduler = AccumulatedPoolScheduler(
            random_sources={"outbound": MutatingChoice(), "inbound": random.Random(1)}
        )
        scheduler.enroll_registered_wallet(token, now=0)
        for i in range(3):
            scheduler.emit_real("outbound", token, bytes(CELL_BYTES), now=i)
        before = tuple(scheduler.events["outbound"])
        with self.assertRaises(AttributeError):
            scheduler.allocate_cover("outbound", now=3)
        self.assertEqual(tuple(scheduler.events["outbound"]), before)
        self.assertEqual(scheduler.available_cover("outbound"), 1)
