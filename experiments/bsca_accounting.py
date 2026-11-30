"""Offline synthetic traffic accounting; not a privacy protocol."""
from dataclasses import dataclass
from random import Random

@dataclass(frozen=True)
class Counts:
    genuine_submissions: int
    synthetic_submissions: int
    genuine_discoveries: int
    synthetic_discoveries: int
    submission_bytes: int
    discovery_bytes: int

    def __post_init__(self):
        if any(type(v) is not int or v < 0 for v in vars(self).values()):
            raise ValueError("counts and sizes must be nonnegative integers")

    def total_bytes(self):
        return ((self.genuine_submissions + self.synthetic_submissions)
                * self.submission_bytes +
                (self.genuine_discoveries + self.synthetic_discoveries)
                * self.discovery_bytes)

    def baseline_bytes(self):
        return (self.genuine_submissions * self.submission_bytes +
                self.genuine_discoveries * self.discovery_bytes)

    def overhead_bytes(self):
        return self.total_bytes() - self.baseline_bytes()

def prior_accuracy(genuine, synthetic):
    if any(type(v) is not int or v < 0 for v in (genuine, synthetic)):
        raise ValueError("invalid counts")
    total = genuine + synthetic
    return max(genuine, synthetic) / total if total else None


# This offline model is not production transport code. Each synthetic event gets
# an independent fair coin for whether its abstract amount is replaced by a
# draw from the configured domain. The debug flag is never a wire field.
TRANSIT_DIRECTIONS = ("outgoing_submission", "incoming_discovery")
AMOUNT_RANDOMIZATION_PROBABILITY = 0.5

@dataclass(frozen=True)
class SyntheticAmountObservation:
    direction: str
    observed_amount: int
    amount_randomized: bool


def synthetic_amount_observation(
    nominal_amount: int,
    direction: str,
    rng: Random,
    *,
    amount_min: int = 0,
    amount_max: int = 255,
) -> SyntheticAmountObservation:
    """Return an offline-only amount sample for one synthetic transit event.

    A fair RNG bit is sampled independently for every event in both directions.
    On heads, the abstract amount is drawn uniformly from the configured
    inclusive domain; on tails, the supplied synthetic nominal amount is used.
    The amount_randomized flag is experiment instrumentation and must never be
    serialized or exposed to a network observer.
    """
    if direction not in TRANSIT_DIRECTIONS:
        raise ValueError("direction must be outgoing_submission or incoming_discovery")
    values = (nominal_amount, amount_min, amount_max)
    if any(type(value) is not int for value in values):
        raise ValueError("amounts must be integers")
    if amount_min < 0 or amount_max < amount_min:
        raise ValueError("invalid amount domain")
    if not amount_min <= nominal_amount <= amount_max:
        raise ValueError("nominal amount must be in the configured domain")

    randomized = bool(rng.getrandbits(1))
    observed = rng.randint(amount_min, amount_max) if randomized else nominal_amount
    return SyntheticAmountObservation(direction, observed, randomized)
