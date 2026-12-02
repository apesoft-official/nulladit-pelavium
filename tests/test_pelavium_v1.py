import random
import unittest

import pelavium_v1 as pool


class UniqueBytes:
    def __init__(self):
        self.value = 0

    def __call__(self, size):
        self.value += 1
        return self.value.to_bytes(size, "big")


class PelaviumV1Test(unittest.TestCase):
    def scheduler(self):
        return pool.AccumulatedPoolScheduler(
            random_sources={
                "outbound": random.Random(1001),
                "inbound": random.Random(2002),
            },
            random_bytes=lambda size: b"s" * size,
            authorization_bytes=UniqueBytes(),
            retirement_bytes=UniqueBytes(),
        )

    @staticmethod
    def token(value):
        return value.to_bytes(pool.OPAQUE_ID_BYTES, "big")

    def test_budget_accumulates_and_never_exceeds_quarter_of_total(self):
        scheduler = self.scheduler()
        busy, quiet = self.token(1), self.token(2)
        scheduler.enroll_registered_wallet(busy, now=0)
        scheduler.enroll_registered_wallet(quiet, now=0)
        real = b"r" * pool.CELL_BYTES
        for index in range(300):
            scheduler.emit_real("outbound", busy, real, now=index * 61)
        self.assertEqual(scheduler.available_cover("outbound"), 100)
        covers = [
            scheduler.allocate_cover("outbound", now=(index + 300) * 61)
            for index in range(100)
        ]
        self.assertEqual({cell.participant_token for cell in covers[:2]}, {busy, quiet})
        self.assertTrue(all(cell.participant_token == quiet for cell in covers[2:]))
        self.assertEqual(scheduler.cover_share("outbound"), 0.25)
        self.assertIsNone(scheduler.allocate_cover("outbound", now=50_000))

    def test_all_registered_wallets_receive_initial_cover_without_compromise_filter(self):
        scheduler = self.scheduler()
        tokens = [self.token(index) for index in range(10, 14)]
        for token in tokens:
            scheduler.enroll_registered_wallet(token, now=0)
        real = b"r" * pool.CELL_BYTES
        for index in range(12):
            scheduler.emit_real("inbound", tokens[0], real, now=index * 61)
        covers = [
            scheduler.allocate_cover("inbound", now=2000 + index * 61).participant_token
            for index in range(4)
        ]
        self.assertEqual(set(covers), set(tokens))

    def test_credit_can_be_redeemed_later_and_then_targets_least_observed(self):
        scheduler = self.scheduler()
        busy, quiet = self.token(20), self.token(21)
        scheduler.enroll_registered_wallet(busy, now=0)
        scheduler.enroll_registered_wallet(quiet, now=0)
        real = b"r" * pool.CELL_BYTES
        for index in range(9):
            scheduler.emit_real("outbound", busy, real, now=index * 61)
        covers = [scheduler.allocate_cover("outbound", now=1000 + index * 61) for index in range(3)]
        self.assertEqual({covers[0].participant_token, covers[1].participant_token}, {busy, quiet})
        self.assertEqual(covers[2].participant_token, quiet)
        self.assertEqual(scheduler.available_cover("outbound"), 0)

    def test_wire_cells_are_fixed_size_and_classification_stays_local(self):
        scheduler = self.scheduler()
        participant = self.token(30)
        scheduler.enroll_registered_wallet(participant, now=0)
        real = b"r" * pool.CELL_BYTES
        genuine = scheduler.emit_real("outbound", participant, real, now=0)
        scheduler.emit_real("outbound", participant, real, now=61)
        scheduler.emit_real("outbound", participant, real, now=122)
        cover = scheduler.allocate_cover("outbound", now=183)
        for cell in (genuine, cover):
            self.assertEqual(len(cell.serialized()), pool.CELL_BYTES)
            self.assertIsInstance(cell.serialized(), bytes)
        self.assertIsNone(genuine.cover_authorization)
        self.assertEqual(len(cover.cover_authorization), pool.OPAQUE_ID_BYTES)

    def test_node_rewards_require_valid_receipt_and_cannot_exceed_cover_budget(self):
        scheduler = self.scheduler()
        participant, node = self.token(40), self.token(41)
        scheduler.enroll_registered_wallet(participant, now=0)
        real = b"r" * pool.CELL_BYTES
        for index in range(3):
            scheduler.emit_real("inbound", participant, real, now=index * 61)
        cover = scheduler.allocate_cover("inbound", now=500)
        verifier = lambda direction, node_id, authorization, token, receipt: receipt == b"valid"
        rewards = pool.CoverRewardLedger(scheduler, verifier, reward_units_per_cell=7)
        with self.assertRaises(ValueError):
            rewards.claim("inbound", node, cover.cover_authorization, b"invalid", now=501)
        self.assertEqual(
            rewards.claim("inbound", node, cover.cover_authorization, b"valid", now=501),
            7,
        )
        with self.assertRaises(ValueError):
            rewards.claim("inbound", node, cover.cover_authorization, b"valid", now=501)
        self.assertEqual(rewards.rewarded_cells["inbound"], scheduler.cover_totals["inbound"])

    def test_wallet_addresses_unpadded_cells_and_unknown_tokens_fail_closed(self):
        scheduler = self.scheduler()
        token = self.token(50)
        scheduler.enroll_registered_wallet(token, now=0)
        with self.assertRaises(ValueError):
            scheduler.enroll_registered_wallet("0x" + "1" * 40)
        with self.assertRaises(ValueError):
            scheduler.emit_real("outbound", token, b"short", now=0)
        with self.assertRaises(ValueError):
            scheduler.emit_real("outbound", self.token(51), b"r" * pool.CELL_BYTES, now=0)

    def test_direction_resource_budget_and_unknown_direction_fail_closed(self):
        scheduler = self.scheduler()
        token = self.token(60)
        scheduler.enroll_registered_wallet(token, now=0)
        real = b"r" * pool.CELL_BYTES
        for _ in range(pool.MAX_CELLS_PER_DIRECTION_WINDOW):
            scheduler.emit_real("outbound", token, real, now=1)
        with self.assertRaises(OverflowError):
            scheduler.emit_real("outbound", token, real, now=1)
        with self.assertRaises(ValueError):
            scheduler.available_cover("sideways")

    def test_research_does_not_self_authorize_production(self):
        self.assertFalse(pool.production_ready())

    def test_abandoned_lease_ages_out_without_excluding_active_compromised_wallet(self):
        scheduler = self.scheduler()
        abandoned, active = self.token(70), self.token(71)
        abandoned_deadline = scheduler.enroll_registered_wallet(abandoned, now=0)
        active_deadline = scheduler.enroll_registered_wallet(active, now=0)
        self.assertEqual(abandoned_deadline, pool.MIN_COVERAGE_LIMIT_SECONDS)
        self.assertEqual(active_deadline, pool.MIN_COVERAGE_LIMIT_SECONDS)
        real = b"r" * pool.CELL_BYTES
        for index in range(3):
            scheduler.emit_real("outbound", active, real, now=index)
        cover = scheduler.allocate_cover(
            "outbound", now=pool.MIN_COVERAGE_LIMIT_SECONDS + 1
        )
        self.assertEqual(cover.participant_token, active)
        self.assertEqual(scheduler.participants["outbound"][abandoned].cover_cells, 0)
        self.assertTrue(scheduler.participants["outbound"][abandoned].retired)
        self.assertFalse(scheduler.participants["outbound"][active].retired)
        self.assertEqual(len(scheduler.retirements), 1)
        cohort = scheduler.retirements[0]
        self.assertEqual(cohort.cohort_size, 5)
        self.assertEqual(len(scheduler._retirement_members[cohort.commitment]), 5)
        self.assertIn(abandoned, scheduler._retirement_members[cohort.commitment])

    def test_budget_can_extend_but_never_shorten_two_year_rolling_limit(self):
        scheduler = self.scheduler()
        participant = self.token(72)
        first_deadline = scheduler.enroll_registered_wallet(participant, now=0)
        self.assertEqual(first_deadline, pool.MIN_COVERAGE_LIMIT_SECONDS)
        real = b"r" * pool.CELL_BYTES
        for index in range(300):
            scheduler.emit_real("inbound", participant, real, now=index * 61)
        before = scheduler.participants["inbound"][participant].coverage_deadline
        renewed = scheduler.renew_eligibility(participant, now=20_000)
        self.assertGreaterEqual(renewed, before)
        self.assertGreater(renewed, 20_000 + pool.MIN_COVERAGE_LIMIT_SECONDS)

    def test_final_expiry_cannot_be_revived_before_retirement_sweep(self):
        scheduler = self.scheduler()
        token = self.token(73)
        deadline = scheduler.enroll_registered_wallet(token, now=0)
        renewed = scheduler.renew_eligibility(token, now=deadline - 1)
        self.assertGreaterEqual(renewed, deadline)
        for action in (
            lambda: scheduler.renew_eligibility(token, now=renewed),
            lambda: scheduler.enroll_registered_wallet(token, now=renewed),
            lambda: scheduler.emit_real("outbound", token, b"r" * pool.CELL_BYTES, now=renewed),
        ):
            with self.assertRaises(ValueError):
                action()
        self.assertEqual(scheduler.real_totals["outbound"], 0)
        cohorts = scheduler.retire_expired(now=renewed)
        self.assertEqual(len(cohorts), 1)
        self.assertEqual(cohorts[0].cohort_size, 5)
        self.assertEqual(scheduler.retire_expired(now=renewed), [])
        self.assertEqual(scheduler.cover_totals, {"outbound": 0, "inbound": 0})
        self.assertGreater(scheduler.enroll_registered_wallet(self.token(74), now=renewed), renewed)

    def test_invalid_initial_eligibility_clock_does_not_create_token(self):
        scheduler = self.scheduler()
        token = self.token(75)
        for now in (float("nan"), float("inf"), True):
            with self.assertRaises(ValueError):
                scheduler.enroll_registered_wallet(token, now=now)
        self.assertNotIn(token, scheduler.participants["outbound"])
        self.assertNotIn(token, scheduler.participants["inbound"])

    def test_expired_or_unretrieved_cover_cannot_earn_node_reward(self):
        scheduler = self.scheduler()
        participant, node = self.token(80), self.token(81)
        scheduler.enroll_registered_wallet(participant, now=0)
        real = b"r" * pool.CELL_BYTES
        for index in range(3):
            scheduler.emit_real("inbound", participant, real, now=index)
        cover = scheduler.allocate_cover("inbound", now=10)
        verifier = lambda direction, node_id, authorization, token, receipt: receipt == b"retrieved"
        rewards = pool.CoverRewardLedger(scheduler, verifier)
        with self.assertRaises(ValueError):
            rewards.claim("inbound", node, cover.cover_authorization, b"delivered-only", now=11)
        with self.assertRaises(ValueError):
            rewards.claim(
                "inbound",
                node,
                cover.cover_authorization,
                b"retrieved",
                now=10 + pool.COVER_AUTHORIZATION_SECONDS,
            )
        self.assertEqual(rewards.rewarded_cells["inbound"], 0)

    def test_per_token_epoch_reward_cap_bounds_sustainable_compensation(self):
        scheduler = self.scheduler()
        participant, node = self.token(90), self.token(91)
        scheduler.enroll_registered_wallet(participant, now=0)
        real = b"r" * pool.CELL_BYTES
        for index in range(6):
            scheduler.emit_real("outbound", participant, real, now=index * 61)
        covers = [scheduler.allocate_cover("outbound", now=1000 + index) for index in range(2)]
        verifier = lambda direction, node_id, authorization, token, receipt: receipt == b"retrieved"
        rewards = pool.CoverRewardLedger(
            scheduler,
            verifier,
            max_rewarded_cover_per_token_epoch=1,
        )
        self.assertEqual(
            rewards.claim("outbound", node, covers[0].cover_authorization, b"retrieved", now=1002),
            1,
        )
        with self.assertRaises(ValueError):
            rewards.claim("outbound", node, covers[1].cover_authorization, b"retrieved", now=1002)
        self.assertEqual(rewards.rewarded_cells["outbound"], 1)


if __name__ == "__main__":
    unittest.main()
