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

    @property
    def observed_cells(self):
        return self.real_cells + self.cover_cells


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

    def __init__(self, random_sources=None, random_bytes=None, authorization_bytes=None):
        self.random_sources = random_sources or {
            direction: secrets.SystemRandom() for direction in DIRECTIONS
        }
        if set(self.random_sources) != set(DIRECTIONS):
            raise ValueError("Independent random source required per direction")
        if self.random_sources["outbound"] is self.random_sources["inbound"]:
            raise ValueError("Directions must not share random-source state")
        self.random_bytes = random_bytes or secrets.token_bytes
        self.authorization_bytes = authorization_bytes or secrets.token_bytes
        self.events = {direction: deque() for direction in DIRECTIONS}
        self.participants = {direction: {} for direction in DIRECTIONS}
        self.real_totals = {direction: 0 for direction in DIRECTIONS}
        self.cover_totals = {direction: 0 for direction in DIRECTIONS}
        self._reward_authorizations = {direction: set() for direction in DIRECTIONS}

    @staticmethod
    def _validate_opaque_id(value, label):
        if not isinstance(value, bytes) or len(value) != OPAQUE_ID_BYTES:
            raise ValueError(f"{label} must be an opaque 32-byte value")

    @staticmethod
    def _validate_cell(real_cell):
        if not isinstance(real_cell, bytes) or len(real_cell) != CELL_BYTES:
            raise ValueError("Real cell must already be opaque and fixed-size")

    def enroll_registered_wallet(self, participant_token):
        """Enroll an opaque proof-of-registration token without compromise filtering."""
        self._validate_opaque_id(participant_token, "Participant token")
        for direction in DIRECTIONS:
            self.participants[direction].setdefault(participant_token, _ParticipantState())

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
        states = self.participants[direction]
        if not states:
            raise ValueError("At least one registered participant is required")
        if self.available_cover(direction) == 0:
            return None

        never_covered = [token for token, state in states.items() if state.cover_cells == 0]
        if never_covered:
            candidates = sorted(never_covered)
        else:
            lowest = min(state.observed_cells for state in states.values())
            candidates = sorted(
                token for token, state in states.items() if state.observed_cells == lowest
            )
        chosen = self.random_sources[direction].choice(candidates)
        now = time.monotonic() if now is None else now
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
        self._reward_authorizations[direction].add(authorization)
        return ScheduledCell(wire, True, False, chosen, authorization)

    def consume_reward_authorization(self, direction, authorization):
        """Atomically consume one issued synthetic-cell reward authorization."""
        if direction not in DIRECTIONS:
            raise ValueError("Unknown pool direction")
        self._validate_opaque_id(authorization, "Cover authorization")
        issued = self._reward_authorizations[direction]
        if authorization not in issued:
            return False
        issued.remove(authorization)
        return True

    def cover_share(self, direction):
        if direction not in DIRECTIONS:
            raise ValueError("Unknown pool direction")
        total = self.real_totals[direction] + self.cover_totals[direction]
        return 0.0 if total == 0 else self.cover_totals[direction] / total


class CoverRewardLedger:
    """Cap node reward claims to scheduled cover with verified delivery receipts."""

    def __init__(self, scheduler, verify_delivery_receipt, reward_units_per_cell=1):
        if not callable(verify_delivery_receipt):
            raise ValueError("A delivery-receipt verifier is required")
        if not isinstance(reward_units_per_cell, int) or reward_units_per_cell <= 0:
            raise ValueError("Reward units must be a positive integer")
        self.scheduler = scheduler
        self.verify_delivery_receipt = verify_delivery_receipt
        self.reward_units_per_cell = reward_units_per_cell
        self.rewarded_cells = {direction: 0 for direction in DIRECTIONS}

    def claim(self, direction, node_id, authorization, signed_receipt):
        self.scheduler._validate_opaque_id(node_id, "Node id")
        self.scheduler._validate_opaque_id(authorization, "Cover authorization")
        if not self.verify_delivery_receipt(direction, node_id, authorization, signed_receipt):
            raise ValueError("Invalid synthetic delivery receipt")
        if not self.scheduler.consume_reward_authorization(direction, authorization):
            raise ValueError("Unknown or replayed cover authorization")
        self.rewarded_cells[direction] += 1
        if self.rewarded_cells[direction] > self.scheduler.cover_totals[direction]:
            raise AssertionError("Rewarded cover exceeded the synthetic-cell budget")
        return self.reward_units_per_cell


def production_ready():
    """Research evidence and owner direction do not bypass release governance."""
    return False
