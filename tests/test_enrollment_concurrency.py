"""RESEARCH ONLY — NOT DEPLOYED. Synthetic scheduler state checks.
NODSEL: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
"""
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
import unittest

from pelavium_v1 import AccumulatedPoolScheduler, CELL_BYTES, DIRECTIONS, OPAQUE_ID_BYTES


class EnrollmentConcurrencyTest(unittest.TestCase):
    def test_duplicate_registration_preserves_existing_message_accounting(self):
        for _ in range(12):
            scheduler = AccumulatedPoolScheduler(messaging_only=True)
            token = (1).to_bytes(OPAQUE_ID_BYTES, "big")
            scheduler.enroll_registered_wallet(token, now=0)
            for direction in DIRECTIONS:
                scheduler.emit_real(direction, token, bytes(CELL_BYTES), now=1)
            start = Barrier(8, timeout=5)

            def renew():
                start.wait()
                return scheduler.enroll_registered_wallet(token, now=2)

            with ThreadPoolExecutor(max_workers=8) as pool:
                futures = [pool.submit(renew) for _ in range(8)]
                deadlines = [future.result(timeout=10) for future in futures]
            self.assertEqual(len(set(deadlines)), 1)
            for direction in DIRECTIONS:
                self.assertEqual(set(scheduler.participants[direction]), {token})
                state = scheduler.participants[direction][token]
                self.assertEqual(state.coverage_deadline, deadlines[0])
                self.assertEqual(state.real_cells, 1)
                self.assertEqual(scheduler.real_totals[direction], 1)
                self.assertEqual(list(scheduler.events[direction]), [1])
                self.assertFalse(scheduler._reward_authorizations[direction])

    def test_expired_registration_cannot_renew_during_retirement(self):
        for _ in range(12):
            scheduler = AccumulatedPoolScheduler(messaging_only=True)
            token = (1).to_bytes(OPAQUE_ID_BYTES, "big")
            deadline = scheduler.enroll_registered_wallet(token, now=0)
            start = Barrier(2, timeout=5)

            def renew():
                start.wait()
                with self.assertRaisesRegex(ValueError, "must rotate"):
                    scheduler.enroll_registered_wallet(token, now=deadline)

            def retire():
                start.wait()
                return scheduler.retire_expired(now=deadline)

            with ThreadPoolExecutor(max_workers=2) as pool:
                renewal = pool.submit(renew)
                retirement = pool.submit(retire)
                renewal.result(timeout=10)
                self.assertEqual(len(retirement.result(timeout=10)), 1)
            self.assertEqual(len(scheduler.retirements), 1)
            for direction in DIRECTIONS:
                state = scheduler.participants[direction][token]
                self.assertTrue(state.retired)
                self.assertEqual(state.coverage_deadline, deadline)
                self.assertEqual(scheduler.real_totals[direction], 0)
                self.assertEqual(scheduler.cover_totals[direction], 0)
                self.assertFalse(scheduler._reward_authorizations[direction])
