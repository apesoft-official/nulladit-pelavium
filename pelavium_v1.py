"""PELAVIUM v1 accumulated cover and capped reward research.

RESEARCH ONLY — ISOLATED SYNTHETIC STAGING CANDIDATE — NOT PRODUCTION.

The model accepts opaque registration-epoch tokens, never wallet addresses.
Every registered token remains cover-eligible, including one controlled by a
compromised wallet. Cover authorizations and delivery-reward accounting remain
local metadata and are not serialized into the fixed-size wire cell.
"""

from collections import deque
from collections.abc import Mapping
from dataclasses import dataclass
from functools import wraps
from threading import RLock
import hashlib
import math
import secrets
import time


PROFILE = "pelavium-shielded-pool-v1-accumulated"
DIRECTIONS = ("outbound", "inbound")
CELL_BYTES = 4096
OPAQUE_ID_BYTES = 32
WINDOW_SECONDS = 60
MAX_CELLS_PER_DIRECTION_WINDOW = 240
MIN_COVERAGE_LIMIT_SECONDS = 2 * 365 * 24 * 60 * 60
MAX_COVERAGE_LIMIT_SECONDS = 10 * 365 * 24 * 60 * 60
BUDGET_EXTENSION_SECONDS_PER_CREDIT = 24 * 60 * 60
RETIREMENT_DECOY_IDENTITIES = 4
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
    coverage_deadline: float = 0
    retired: bool = False

    @property
    def observed_cells(self):
        return self.real_cells + self.cover_cells


@dataclass(frozen=True)
class _CoverAuthorization:
    participant_token: bytes
    expires_at: float
    epoch: int


@dataclass(frozen=True)
class RetirementCohort:
    commitment: bytes
    cohort_size: int
    retired_at: float


def _serialized_scheduler(method):
    """Serialize ordinary scheduler operations within one research instance."""
    @wraps(method)
    def locked(self, *args, **kwargs):
        with self._scheduler_lock:
            return method(self, *args, **kwargs)
    return locked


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
        retirement_bytes=None,
        epoch=0,
        *,
        messaging_only=False,
    ):
        self._scheduler_lock = RLock()
        # Legacy reward fixtures remain separate research; no production approval.
        if type(messaging_only) is not bool:
            raise ValueError("Messaging-only mode must be a boolean")
        if messaging_only and authorization_bytes is not None:
            raise ValueError("Messaging-only mode cannot configure a reward byte source")
        self._messaging_only = messaging_only
        if random_sources is None:
            random_sources = {
                direction: secrets.SystemRandom() for direction in DIRECTIONS
            }
        if not isinstance(random_sources, Mapping) or set(random_sources) != set(DIRECTIONS):
            raise ValueError("Independent random source required per direction")
        self.random_sources = dict(random_sources)
        if self.random_sources["outbound"] is self.random_sources["inbound"]:
            raise ValueError("Directions must not share random-source state")
        if any(not callable(getattr(source, "choice", None))
               for source in self.random_sources.values()):
            raise ValueError("Random sources must provide a callable choice")
        self.random_bytes = self._resolve_byte_source(random_bytes)
        self.authorization_bytes = (None if messaging_only else
                                    self._resolve_byte_source(authorization_bytes))
        self.retirement_bytes = self._resolve_byte_source(retirement_bytes)
        if type(epoch) is not int or not 0 <= epoch < (1 << 64):
            raise ValueError("Epoch must be a non-negative integer fitting unsigned 64 bits")
        self.epoch = epoch
        self.events = {direction: deque() for direction in DIRECTIONS}
        self.participants = {direction: {} for direction in DIRECTIONS}
        self.real_totals = {direction: 0 for direction in DIRECTIONS}
        self.cover_totals = {direction: 0 for direction in DIRECTIONS}
        self._reward_authorizations = {direction: {} for direction in DIRECTIONS}
        self.retirements = []
        self._retirement_members = {}

    @staticmethod
    def _resolve_byte_source(source):
        """Use defaults only when omitted; reject malformed fixture configuration."""
        if source is None:
            return secrets.token_bytes
        if not callable(source):
            raise ValueError("Byte source must be callable")
        return source

    @staticmethod
    def _validate_opaque_id(value, label):
        if not isinstance(value, bytes) or len(value) != OPAQUE_ID_BYTES:
            raise ValueError(f"{label} must be an opaque 32-byte value")

    @staticmethod
    def _validate_cell(real_cell):
        if not isinstance(real_cell, bytes) or len(real_cell) != CELL_BYTES:
            raise ValueError("Real cell must already be opaque and fixed-size")

    @staticmethod
    def _validate_clock(now):
        """Resolve a finite scheduler clock before changing research state."""
        now = time.monotonic() if now is None else now
        try:
            valid = type(now) in (int, float) and math.isfinite(now)
        except OverflowError:
            valid = False
        if not valid:
            raise ValueError("Invalid scheduler clock")
        return now

    @_serialized_scheduler
    def enroll_registered_wallet(self, participant_token, now=None):
        """Enroll an opaque token with a rolling minimum two-year deadline."""
        self._validate_opaque_id(participant_token, "Participant token")
        now = self._validate_clock(now)
        if any(participant_token in self.participants[d] for d in DIRECTIONS):
            return self.renew_eligibility(participant_token, now)
        # A new registration must not reuse a historical cohort member.
        # Reuse only existing in-memory records; no new retention or indexing.
        if any(participant_token in members for members in self._retirement_members.values()):
            raise ValueError("Participant token conflicts with a recorded retirement identity")
        for direction in DIRECTIONS:
            self.participants[direction][participant_token] = _ParticipantState()
        return self._extend_eligibility(participant_token, now)

    @_serialized_scheduler
    def coverage_limit_seconds(self):
        """Return a two-to-ten-year rolling limit extended by current budget runway."""
        active = sum(
            not state.retired for state in self.participants["outbound"].values()
        )
        if active == 0:
            return MIN_COVERAGE_LIMIT_SECONDS
        credits = sum(self.available_cover(direction) for direction in DIRECTIONS)
        extension = (credits // active) * BUDGET_EXTENSION_SECONDS_PER_CREDIT
        return min(
            MAX_COVERAGE_LIMIT_SECONDS,
            MIN_COVERAGE_LIMIT_SECONDS + extension,
        )

    @_serialized_scheduler
    def renew_eligibility(self, participant_token, now=None):
        """Roll coverage forward; budget may extend but never shorten granted time."""
        self._validate_opaque_id(participant_token, "Participant token")
        now = self._validate_clock(now)
        self._require_live_participant(participant_token, now)
        return self._extend_eligibility(participant_token, now)

    def _require_live_participant(self, participant_token, now):
        if any(participant_token not in self.participants[d] for d in DIRECTIONS):
            raise ValueError("Participant token is not registered for this epoch")
        if any(self.participants[d][participant_token].retired or
               self.participants[d][participant_token].coverage_deadline <= now
               for d in DIRECTIONS):
            raise ValueError("Expired or retired participant must rotate to a new opaque epoch token")

    def _extend_eligibility(self, participant_token, now):
        coverage_deadline = now + self.coverage_limit_seconds()
        for direction in DIRECTIONS:
            state = self.participants[direction][participant_token]
            state.coverage_deadline = max(state.coverage_deadline, coverage_deadline)
        return self.participants["outbound"][participant_token].coverage_deadline

    @_serialized_scheduler
    def retire_expired(self, now=None):
        """Retire each expired real token with four hidden synthetic identities."""
        now = self._validate_clock(now)
        pending = []
        batch_decoys = set()
        states = self.participants["outbound"]
        expired = sorted(
            token
            for token, state in states.items()
            if not state.retired and state.coverage_deadline <= now
        )
        if not expired:
            return []
        # Reuse the existing in-memory research records; no new retention.
        recorded_members = {member for members in self._retirement_members.values()
                            for member in members}
        for token in expired:
            decoys = []
            for _ in range(RETIREMENT_DECOY_IDENTITIES):
                decoy = self.retirement_bytes(OPAQUE_ID_BYTES)
                self._validate_opaque_id(decoy, "Retirement decoy")
                if decoy in states or decoy in batch_decoys or decoy in recorded_members:
                    raise ValueError("Retirement decoy generator repeated an identity")
                batch_decoys.add(decoy)
                decoys.append(decoy)
            members = tuple(sorted([token, *decoys]))
            nonce = self.retirement_bytes(OPAQUE_ID_BYTES)
            self._validate_opaque_id(nonce, "Retirement nonce")
            commitment = hashlib.sha256(
                b"PELAVIUM:RETIREMENT-COHORT:V1"
                + self.epoch.to_bytes(8, "big")
                + b"".join(members)
                + nonce
            ).digest()
            cohort = RetirementCohort(
                commitment=commitment,
                cohort_size=1 + RETIREMENT_DECOY_IDENTITIES,
                retired_at=now,
            )
            pending.append((token, cohort, members))
        # Validate the complete batch before committing any retirement state.
        for token, cohort, members in pending:
            for direction in DIRECTIONS:
                self.participants[direction][token].retired = True
            self.retirements.append(cohort)
            self._retirement_members[cohort.commitment] = members
        return [cohort for _, cohort, _ in pending]

    def _validate_admission_clock(self, direction, now):
        if direction not in DIRECTIONS:
            raise ValueError("Unknown pool direction")
        now = self._validate_clock(now)
        events = self.events[direction]
        if events and now < events[-1]:
            raise ValueError("Scheduler admission clock moved backwards")
        return now

    def _bounded(self, direction, now, *, reserve=True):
        now = self._validate_admission_clock(direction, now)
        events = self.events[direction]
        # Keep admission checks read-only until a cell has passed validation.
        expired = 0
        for timestamp in events:
            if timestamp > now - WINDOW_SECONDS:
                break
            expired += 1
        if len(events) - expired >= MAX_CELLS_PER_DIRECTION_WINDOW:
            raise OverflowError("PELAVIUM direction budget exhausted")
        if reserve:
            for _ in range(expired):
                events.popleft()
            events.append(now)

    @_serialized_scheduler
    def emit_real(self, direction, participant_token, real_cell, now=None):
        """Account for and emit one genuine fixed-size pool cell."""
        self._validate_opaque_id(participant_token, "Participant token")
        self._validate_cell(real_cell)
        now = self._validate_admission_clock(direction, now)
        # Expiry is effective at the deadline, not only after a retirement sweep.
        # Reject before reserving capacity or extending either directional lease.
        self._require_live_participant(participant_token, now)
        state = self.participants[direction][participant_token]
        self._bounded(direction, now)
        self._extend_eligibility(participant_token, now)
        state.real_cells += 1
        self.real_totals[direction] += 1
        return ScheduledCell(real_cell, False, True, participant_token)

    @_serialized_scheduler
    def available_cover(self, direction):
        """Return accumulated capacity under a 25%-of-total hard ceiling."""
        if direction not in DIRECTIONS:
            raise ValueError("Unknown pool direction")
        # C / (R + C) <= 1/4 is equivalent to C <= floor(R / 3).
        return max(0, self.real_totals[direction] // 3 - self.cover_totals[direction])

    @_serialized_scheduler
    def allocate_cover(self, direction, now=None):
        """Spend one credit across every registered token, without exclusions."""
        if direction not in DIRECTIONS:
            raise ValueError("Unknown pool direction")
        now = self._validate_admission_clock(direction, now)
        self.retire_expired(now)
        states = self.participants[direction]
        if not states:
            raise ValueError("At least one registered participant is required")
        if self.available_cover(direction) == 0:
            return None

        eligible_states = {
            token: state
            for token, state in states.items()
            if not state.retired and state.coverage_deadline > now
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
        self._bounded(direction, now, reserve=False)
        # Fixture selectors must return an element of the offered sequence.
        # Freeze the offered values so a callback cannot mutate the validation set.
        offered = tuple(candidates)
        chosen = self.random_sources[direction].choice(offered)
        self._validate_opaque_id(chosen, "Selected participant token")
        if chosen not in offered:
            raise ValueError("Selector returned a token outside its offered candidates")
        wire = self.random_bytes(CELL_BYTES)
        if not isinstance(wire, bytes) or len(wire) != CELL_BYTES:
            raise ValueError("Cover generator returned invalid cell")
        authorization = None
        if not self._messaging_only:
            authorization = self.authorization_bytes(OPAQUE_ID_BYTES)
            self._validate_opaque_id(authorization, "Cover authorization")
            if authorization in self._reward_authorizations[direction]:
                raise ValueError("Cover authorization generator repeated a value")
        self._bounded(direction, now)
        states[chosen].cover_cells += 1
        self.cover_totals[direction] += 1
        if not self._messaging_only:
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

    @_serialized_scheduler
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
        if scheduler._messaging_only:
            raise ValueError("Reward ledger is disabled in messaging-only mode")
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
