"""Synthetic crash/retry model; no network or production code."""
import unittest


def simulate(crash, idempotent):
    pending = True
    seen = set()
    effects = 0
    for attempt in range(2):
        if not pending:
            break
        if attempt == 0 and crash == 'before_effect':
            continue
        if not idempotent or 'synthetic-event' not in seen:
            effects += 1
            seen.add('synthetic-event')
        if attempt == 0 and crash == 'after_effect':
            continue
        pending = False
    return effects, pending


class TestIdempotentEffect(unittest.TestCase):
    def test_plain_retry_duplicates_effect(self):
        self.assertEqual(simulate('after_effect', False), (2, False))

    def test_idempotent_retry(self):
        self.assertEqual(simulate('after_effect', True), (1, False))

    def test_crash_before_effect(self):
        self.assertEqual(simulate('before_effect', True), (1, False))

    def test_no_crash(self):
        self.assertEqual(simulate(None, True), (1, False))

    def test_all_model_crash_points(self):
        for crash in (None, 'before_effect', 'after_effect'):
            with self.subTest(crash=crash):
                self.assertEqual(simulate(crash, True), (1, False))
