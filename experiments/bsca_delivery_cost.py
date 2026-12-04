"""RESEARCH ONLY — NOT DEPLOYED. Original NULLADIT aggregate cost model.

Counts are synthetic application envelopes, not measured transport bytes.
Assumes at least one genuine submission and discovery per completed message.
No per-message identifiers, financial accounting, or privacy guarantees.
NODSEL: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
"""
from dataclasses import dataclass
from fractions import Fraction

from experiments.bsca_accounting import Counts


@dataclass(frozen=True)
class DeliveryCost:
    counts: Counts
    delivered_messages: int

    def __post_init__(self):
        if not isinstance(self.counts, Counts):
            raise ValueError("expected aggregate Counts")
        if (type(self.delivered_messages) is not int or
                not 0 <= self.delivered_messages <= min(
                    self.counts.genuine_submissions, self.counts.genuine_discoveries)):
            raise ValueError("invalid delivered-message count for this model")

    def bytes_per_delivered(self):
        if self.delivered_messages == 0:
            return None
        return Fraction(self.counts.total_bytes(), self.delivered_messages)

    def cover_bytes_per_delivered(self):
        if self.delivered_messages == 0:
            return None
        return Fraction(self.counts.overhead_bytes(), self.delivered_messages)


def reconcile_cover_checkpoints(checkpoints):
    """Validate synthetic cumulative counters from a single epoch's origin.

    Each checkpoint must keep the 25% ceiling independently per direction.
    Unspent credits carry between checkpoints. This cannot verify the ordering
    of events between checkpoints, or prove that any transmission occurred.
    The two returned integers are unused submission and discovery credits.
    """
    previous = (0, 0, 0, 0)
    sizes = None
    for counts in checkpoints:
        if not isinstance(counts, Counts):
            raise ValueError("expected cumulative aggregate Counts")
        current = (counts.genuine_submissions, counts.synthetic_submissions,
                   counts.genuine_discoveries, counts.synthetic_discoveries)
        frame_sizes = (counts.submission_bytes, counts.discovery_bytes)
        if any(size <= 0 for size in frame_sizes):
            raise ValueError("frame sizes must be positive")
        if sizes is not None and sizes != frame_sizes:
            raise ValueError("frame sizes changed within the synthetic epoch")
        if any(new < old for new, old in zip(current, previous)):
            raise ValueError("cumulative counters moved backwards")
        if current[1] > current[0] // 3 or current[3] > current[2] // 3:
            raise ValueError("directional cover budget exceeded")
        previous, sizes = current, frame_sizes
    if sizes is None:
        raise ValueError("at least one checkpoint is required")
    return previous[0] // 3 - previous[1], previous[2] // 3 - previous[3]
