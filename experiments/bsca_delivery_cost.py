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
