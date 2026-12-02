"""PELAVIUM v1 shielded-pool scheduling research.

RESEARCH ONLY — ISOLATED SYNTHETIC STAGING CANDIDATE — NOT PRODUCTION.

The pool sees fixed-size opaque cells only. Cover selection happens at the
client boundary independently for each direction. The local `synthetic` label
exists for tests and accounting and is never part of the wire cell.
"""

from collections import deque
from dataclasses import dataclass
import secrets
import time


PROFILE = "pelavium-shielded-pool-v1"
DIRECTIONS = ("outbound", "inbound")
CELL_BYTES = 4096
COVER_PROBABILITY = 0.25
WINDOW_SECONDS = 60
MAX_CELLS_PER_DIRECTION_WINDOW = 240


@dataclass(frozen=True)
class ScheduledCell:
    wire: bytes
    synthetic: bool
    consumed_real: bool

    def serialized(self) -> bytes:
        """Return the entire visible cell; classification labels stay local."""
        return self.wire


class DirectionalScheduler:
    """Bounded independent 25% cover decisions for each active direction.

    A caller retains its queued real cell when `consumed_real` is false. If no
    real cell is queued, a non-cover decision emits nothing. Therefore 25% is
    the expected per-opportunity cover probability, not a promise that finite
    traffic or quiet periods contain exactly one quarter cover cells.
    """

    def __init__(self, random_sources=None, random_bytes=None):
        self.random_sources = random_sources or {
            direction: secrets.SystemRandom() for direction in DIRECTIONS
        }
        if set(self.random_sources) != set(DIRECTIONS):
            raise ValueError("Independent random source required per direction")
        if self.random_sources["outbound"] is self.random_sources["inbound"]:
            raise ValueError("Directions must not share random-source state")
        self.random_bytes = random_bytes or secrets.token_bytes
        self.events = {direction: deque() for direction in DIRECTIONS}

    def _bounded(self, direction, now):
        if direction not in DIRECTIONS:
            raise ValueError("Unknown pool direction")
        events = self.events[direction]
        while events and events[0] <= now - WINDOW_SECONDS:
            events.popleft()
        if len(events) >= MAX_CELLS_PER_DIRECTION_WINDOW:
            raise OverflowError("PELAVIUM direction budget exhausted")
        events.append(now)

    def schedule(self, direction, real_cell=None, now=None):
        if real_cell is not None and (
            not isinstance(real_cell, bytes) or len(real_cell) != CELL_BYTES
        ):
            raise ValueError("Real cell must already be opaque and fixed-size")
        now = time.monotonic() if now is None else now
        if not isinstance(now, (int, float)):
            raise ValueError("Invalid scheduler clock")
        source = self.random_sources.get(direction)
        if source is None:
            raise ValueError("Unknown pool direction")
        cover = source.random() < COVER_PROBABILITY
        if not cover and real_cell is None:
            return None
        self._bounded(direction, now)
        if cover:
            wire = self.random_bytes(CELL_BYTES)
            if not isinstance(wire, bytes) or len(wire) != CELL_BYTES:
                raise ValueError("Cover generator returned invalid cell")
            return ScheduledCell(wire=wire, synthetic=True, consumed_real=False)
        return ScheduledCell(wire=real_cell, synthetic=False, consumed_real=True)


def production_ready():
    """Research evidence cannot authorize production adoption."""
    return False
