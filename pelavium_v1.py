"""PELAVIUM v1 accumulated cover and capped reward research.

RESEARCH ONLY — ISOLATED SYNTHETIC STAGING CANDIDATE — NOT PRODUCTION.

The model accepts opaque registration-epoch tokens, never wallet addresses.
Every registered token remains cover-eligible, including one controlled by a
compromised wallet. Cover authorizations and delivery-reward accounting remain
local metadata and are not serialized into the fixed-size wire cell.
"""

from collections import deque
from dataclasses import dataclass
import secrets
import time


PROFILE = "pelavium-shielded-pool-v1-accumulated"
DIRECTIONS = ("outbound", "inbound")
CELL_BYTES = 4096
OPAQUE_ID_BYTES = 32
WINDOW_SECONDS = 60
MAX_CELLS_PER_DIRECTION_WINDOW = 240
DEFAULT_ELIGIBILITY_LEASE_SECONDS = 86_400
MAX_ELIGIBILITY_LEASE_SECONDS = 604_800
COVER_AUTHORIZATION_SECONDS = 3_600
DEFAULT_MAX_REWARDED_COVER_PER_TOKEN_EPOCH = 4


@dataclass(frozen=True)
class ScheduledCell:
    wire: bytes
    synthetic: bool
    consumed_real: bool
    participant_token: bytes
    cover_authorization: bytes | None = None

    def serialized(self) -> bytes:
        """Return the complete visible cell; local labels never cross the wire."""
        return self.wire


@dataclass
class _ParticipantState:
    real_cells: int = 0
    cover_cells: int = 0
    eligible_until: float = 0

    @property
    def observed_cells(self):
        return self.real_cells + self.cover_cells


@dataclass(frozen=True)
class _CoverAuthorization:
    participant_token: bytes
    expires_at: float
    epoch: int


class AccumulatedPoolScheduler:
    """Allocate a hard-capped, pool-wide cover budget across all registrations.

    Every three genuine cells accrue one synthetic-cell authorization, keeping
    synthetic traffic at or below 25% of combined emitted traffic. Capacity is
    not tied to the wallet that generated the genuine traffic and may be spent
    later. Each registered token gets initial coverage as budget becomes
    available; after that, cover is assigned to the least-observed token, with
    randomized tie-breaking from independent per-direction sources.

    This is bounded max-min mitigation, not proof of zero correlation. A fixed
    25% budget cannot erase arbitrary differences in genuine traffic volume.
    """

    def __init__(
        self,
        random_sources=None,
        random_bytes=None,
        authorization_bytes=None,
        epoch=0,
    ):
        self.random_sources = random_sources or {
            direction: secrets.SystemRandom() for direction in DIRECTIONS
        }
        if set(self.random_sources) != set(DIRECTIONS):
            raise ValueError("Independent random source required per direction")
        if self.random_sources["outbound"] is self.random_sources["inbound"]:
            raise ValueError("Directions must not share random-source state")
        self.random_bytes = random_bytes or secrets.token_bytes
        self.authorization_bytes = authorization_bytes or secrets.token_bytes
        if not isinstance(epoch, int) or epoch < 0:
            raise ValueError("Epoch must be a non-negative integer")
        self.epoch = epoch
        self.events = {direction: deque() for direction in DIRECTIONS}
        self.participants = {direction: {} for direction in DIRECTIONS}
        self.real_totals = {direction: 0 for direction in DIRECTIONS}
        self.cover_totals = {direction: 0 for direction in DIRECTIONS}
        self._reward_authorizations = {direction: {} for direction in DIRECTIONS}

    @staticmethod
    def _validate_opaque_id(value, label):
        if not isinstance(value, bytes) or len(value) != OPAQUE_ID_BYTES:
            raise ValueError(f"{label} must be an opaque 32-byte value")

    @staticmethod
    def _validate_cell(real_cell):
        if not isinstance(real_cell, bytes) or len(real_cell) != CELL_BYTES:
            raise ValueError("Real cell must already be opaque and fixed-size")

    def enroll_registered_wallet(self, participant_token, now=None, lease_seconds=None):
        """Enroll and lease an opaque token without compromise-status filtering."""
        self._validate_opaque_id(participant_token, "Participant token")
        for direction in DIRECTIONS:
            self.participants[direction].setdefault(participant_token, _ParticipantState())
        return self.renew_eligibility(participant_token, now, lease_seconds)

    def renew_eligibility(self, participant_token, now=None, lease_seconds=None):
        """Renew bounded cover eligibility; ordinary messaging is not gated by it."""
        self._validate_opaque_id(participant_token, "Participant token")
        if any(participant_token not in self.participants[d] for d in DIRECTIONS):
            raise ValueError("Participant token is not registered for this epoch")
        now = time.monotonic() if now is None else now
        lease_seconds = (
            DEFAULT_ELIGIBILITY_LEASE_SECONDS if lease_seconds is None else lease_seconds
        )
        if not isinstance(now, (int, float)):
            raise ValueError("Invalid eligibility clock")
        if (
            not isinstance(lease_seconds, (int, float))
            or lease_seconds <= 0
            or lease_seconds > MAX_ELIGIBILITY_LEASE_SECONDS
        ):
            raise ValueError("Eligibility lease is outside the bounded range")
        eligible_until = now + lease_seconds
        for direction in DIRECTIONS:
            self.participants[direction][participant_token].eligible_until = eligible_until
        return eligible_until

    def _bounded(self, direction, now):
        if direction not in DIRECTIONS:
            raise ValueError("Unknown pool direction")
        if not isinstance(now, (int, float)):
            raise ValueError("Invalid scheduler clock")
        events = self.events[direction]
        while events and events[0] <= now - WINDOW_SECONDS:
            events.popleft()
        if len(events) >= MAX_CELLS_PER_DIRECTION_WINDOW:
            raise OverflowError("PELAVIUM direction budget exhausted")
        events.append(now)

    def emit_real(self, direction, participant_token, real_cell, now=None):
        """Account for and emit one genuine fixed-size pool cell."""
        self._validate_opaque_id(participant_token, "Participant token")
        self._validate_cell(real_cell)
        state = self.participants.get(direction, {}).get(participant_token)
        if state is None:
            raise ValueError("Participant token is not registered for this epoch")
        now = time.monotonic() if now is None else now
        self._bounded(direction, now)
        state.real_cells += 1
        self.real_totals[direction] += 1
        return ScheduledCell(real_cell, False, True, participant_token)

    def available_cover(self, direction):
        """Return accumulated capacity under a 25%-of-total hard ceiling."""
        if direction not in DIRECTIONS:
            raise ValueError("Unknown pool direction")
        # C / (R + C) <= 1/4 is equivalent to C <= floor(R / 3).
        return max(0, self.real_totals[direction] // 3 - self.cover_totals[direction])

    def allocate_cover(self, direction, now=None):
        """Spend one credit across every registered token, without exclusions."""
        if direction not in DIRECTIONS:
            raise ValueError("Unknown pool direction")
        now = time.monotonic() if now is None else now
        if not isinstance(now, (int, float)):
            raise ValueError("Invalid scheduler clock")
        states = self.participants[direction]
        if not states:
            raise ValueError("At least one registered participant is required")
        if self.available_cover(direction) == 0:
            return None

        eligible_states = {
            token: state for token, state in states.items() if state.eligible_until > now
        }
        if not eligible_states:
            return None

        never_covered = [
            token for token, state in eligible_states.items() if state.cover_cells == 0
        ]
        if never_covered:
            candidates = sorted(never_covered)
        else:
            lowest = min(state.observed_cells for state in eligible_states.values())
            candidates = sorted(
                token
                for token, state in eligible_states.items()
                if state.observed_cells == lowest
            )
        chosen = self.random_sources[direction].choice(candidates)
        self._bounded(direction, now)
        wire = self.random_bytes(CELL_BYTES)
        authorization = self.authorization_bytes(OPAQUE_ID_BYTES)
        if not isinstance(wire, bytes) or len(wire) != CELL_BYTES:
            raise ValueError("Cover generator returned invalid cell")
        self._validate_opaque_id(authorization, "Cover authorization")
        if authorization in self._reward_authorizations[direction]:
            raise ValueError("Cover authorization generator repeated a value")
        states[chosen].cover_cells += 1
        self.cover_totals[direction] += 1
        self._reward_authorizations[direction][authorization] = _CoverAuthorization(
            participant_token=chosen,
            expires_at=now + COVER_AUTHORIZATION_SECONDS,
            epoch=self.epoch,
        )
        return ScheduledCell(wire, True, False, chosen, authorization)

    def consume_reward_authorization(self, direction, authorization, now=None):
        """Atomically consume one issued synthetic-cell reward authorization."""
        if direction not in DIRECTIONS:
            raise ValueError("Unknown pool direction")
        self._validate_opaque_id(authorization, "Cover authorization")
        now = time.monotonic() if now is None else now
        if not isinstance(now, (int, float)):
            raise ValueError("Invalid reward clock")
        issued = self._reward_authorizations[direction]
        record = issued.pop(authorization, None)
        if record is None or record.expires_at <= now:
            return None
        return record

    def cover_share(self, direction):
        if direction not in DIRECTIONS:
            raise ValueError("Unknown pool direction")
        total = self.real_totals[direction] + self.cover_totals[direction]
        return 0.0 if total == 0 else self.cover_totals[direction] / total


class CoverRewardLedger:
    """Cap node reward claims to scheduled cover with verified delivery receipts."""

    def __init__(
        self,
        scheduler,
        verify_delivery_receipt,
        reward_units_per_cell=1,
        max_rewarded_cover_per_token_epoch=None,
    ):
        if not callable(verify_delivery_receipt):
            raise ValueError("A delivery-receipt verifier is required")
        if not isinstance(reward_units_per_cell, int) or reward_units_per_cell <= 0:
            raise ValueError("Reward units must be a positive integer")
        self.scheduler = scheduler
        self.verify_delivery_receipt = verify_delivery_receipt
        self.reward_units_per_cell = reward_units_per_cell
        self.max_rewarded_cover_per_token_epoch = (
            DEFAULT_MAX_REWARDED_COVER_PER_TOKEN_EPOCH
            if max_rewarded_cover_per_token_epoch is None
            else max_rewarded_cover_per_token_epoch
        )
        if (
            not isinstance(self.max_rewarded_cover_per_token_epoch, int)
            or self.max_rewarded_cover_per_token_epoch <= 0
        ):
            raise ValueError("Per-token epoch reward cap must be a positive integer")
        self.rewarded_cells = {direction: 0 for direction in DIRECTIONS}
        self.rewarded_by_token_epoch = {}

    def claim(self, direction, node_id, authorization, signed_receipt, now=None):
        self.scheduler._validate_opaque_id(node_id, "Node id")
        self.scheduler._validate_opaque_id(authorization, "Cover authorization")
        now = time.monotonic() if now is None else now
        record = self.scheduler._reward_authorizations.get(direction, {}).get(authorization)
        if record is None or record.expires_at <= now:
            self.scheduler.consume_reward_authorization(direction, authorization, now)
            raise ValueError("Unknown, replayed or expired cover authorization")
        if not self.verify_delivery_receipt(
            direction,
            node_id,
            authorization,
            record.participant_token,
            signed_receipt,
        ):
            raise ValueError("Invalid synthetic delivery receipt")
        key = (direction, record.epoch, record.participant_token)
        if self.rewarded_by_token_epoch.get(key, 0) >= self.max_rewarded_cover_per_token_epoch:
            raise ValueError("Per-token epoch cover-reward cap exhausted")
        consumed = self.scheduler.consume_reward_authorization(direction, authorization, now)
        if consumed is None:
            raise ValueError("Unknown or replayed cover authorization")
        self.rewarded_cells[direction] += 1
        self.rewarded_by_token_epoch[key] = self.rewarded_by_token_epoch.get(key, 0) + 1
        if self.rewarded_cells[direction] > self.scheduler.cover_totals[direction]:
            raise AssertionError("Rewarded cover exceeded the synthetic-cell budget")
        return self.reward_units_per_cell


def production_ready():
    """Research evidence and owner direction do not bypass release governance."""
    return False
