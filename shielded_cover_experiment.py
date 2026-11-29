"""RESEARCH ONLY — NOT DEPLOYED. Synthetic submission-cover experiment.

No sockets, financial features, reward hooks, production crypto or user data.
Both classes traverse the same fixed-width fixture frame and pool submit path.
"""
from dataclasses import dataclass
from secrets import token_bytes, SystemRandom
from time import perf_counter_ns

from shielded_message_pool import ShieldedMessagePool, SLOT_BYTES, TOKEN_BYTES, MAX_TTL, BATCH_SLOTS, SLOT_PROFILES

FRAME_BYTES = TOKEN_BYTES + 2 + SLOT_BYTES


class CoverBudget:
    """Cover fraction of total offered envelopes, not additive overhead.

    Carry the integer remainder between bounded batches. No idle traffic.
    Rates above 50% are outside the resource budget of this experiment.
    """
    def __init__(self, percent=25):
        if type(percent) is not int or not 0 <= percent <= 50:
            raise ValueError("invalid cover percentage")
        self._percent = percent
        self._remainder = 0

    def plan(self, genuine):
        if type(genuine) is not int or not 0 <= genuine <= BATCH_SLOTS:
            raise ValueError("invalid batch size")
        cover, self._remainder = divmod(
            self._remainder + genuine * self._percent, 100 - self._percent)
        return cover


def encode_frame(grant, envelope, ttl, *, slot_bytes=SLOT_BYTES):
    if type(slot_bytes) is not int or slot_bytes not in SLOT_PROFILES:
        raise ValueError("unsupported fixture slot profile")
    if type(grant) is not bytes or len(grant) != TOKEN_BYTES:
        raise ValueError("invalid frame grant")
    if type(envelope) is not bytes or len(envelope) != slot_bytes:
        raise ValueError("invalid frame envelope")
    if type(ttl) is not int or not 1 <= ttl <= MAX_TTL:
        raise ValueError("invalid frame ttl")
    return grant + ttl.to_bytes(2, "big") + envelope


def submit_frame(pool, frame):
    """Shared local adapter; not a network endpoint."""
    if type(frame) is not bytes or len(frame) != TOKEN_BYTES + 2 + pool.slot_bytes:
        raise ValueError("invalid frame")
    pool.submit(frame[:TOKEN_BYTES], frame[TOKEN_BYTES + 2:],
                int.from_bytes(frame[TOKEN_BYTES:TOKEN_BYTES + 2], "big"))


@dataclass(frozen=True)
class BatchEvidence:
    genuine: int
    cover: int
    frame_bytes: int
    elapsed_ns: int
    genuine_completion_ns: int


def run_batch(pool, budget, recipient_scope, genuine, ttl=30):
    """Single-node synthetic harness; never expose local grant issuer remotely.

    Cover is isolated in fresh random sink scopes for which this harness issues
    no retrieval grants. Both classes use random opaque synthetic payloads.
    No type flag is serialized, and no reward or delivery callback exists.
    A rejected batch is not retried; the caller must discard the experiment.
    """
    if not isinstance(pool, ShieldedMessagePool) or not isinstance(budget, CoverBudget):
        raise ValueError("invalid fixture")
    if type(recipient_scope) is not bytes or len(recipient_scope) != TOKEN_BYTES:
        raise ValueError("invalid recipient scope")
    if type(ttl) is not int or not 1 <= ttl <= MAX_TTL:
        raise ValueError("invalid ttl")
    if type(genuine) is not tuple or len(genuine) > BATCH_SLOTS or any(
            type(item) is not bytes or len(item) != pool.slot_bytes for item in genuine):
        raise ValueError("invalid synthetic batch")
    started = perf_counter_ns()
    cover = budget.plan(len(genuine))
    pending = [(True, recipient_scope, item) for item in genuine]
    for _ in range(cover):
        sink = token_bytes(TOKEN_BYTES)
        while sink == recipient_scope:
            sink = token_bytes(TOKEN_BYTES)
        pending.append((False, sink, token_bytes(pool.slot_bytes)))
    SystemRandom().shuffle(pending)
    last_genuine = 0
    for is_genuine, scope, envelope in pending:
        frame = encode_frame(pool.grant(scope, "submit", ttl), envelope, ttl, slot_bytes=pool.slot_bytes)
        submit_frame(pool, frame)
        if is_genuine:
            last_genuine = perf_counter_ns() - started
    return BatchEvidence(len(genuine), cover, len(pending) * (TOKEN_BYTES + 2 + pool.slot_bytes),
                         perf_counter_ns() - started, last_genuine)


def isolated_experiment(percent=25, batches=12):
    """Aggregate local measurements; no wire, network or recipient latency claim."""
    if type(batches) is not int or not 1 <= batches <= 32:
        raise ValueError("invalid experiment size")
    evidence = []
    budgets = (CoverBudget(percent), CoverBudget(percent))
    for _ in range(batches):
        # Fresh independent fixture pools avoid lifetime capacity artifacts.
        for budget in budgets:
            pool = ShieldedMessagePool()
            evidence.append(run_batch(pool, budget,
                                      token_bytes(TOKEN_BYTES),
                                      tuple(token_bytes(SLOT_BYTES) for _ in range(3))))
    return {
        "batches": len(evidence),
        "genuine": sum(x.genuine for x in evidence),
        "cover": sum(x.cover for x in evidence),
        "submission_frame_bytes": sum(x.frame_bytes for x in evidence),
        "mean_local_batch_ns": sum(x.elapsed_ns for x in evidence) // len(evidence),
        "mean_local_genuine_completion_ns": sum(x.genuine_completion_ns for x in evidence) // len(evidence),
    }


if __name__ == "__main__":
    import json
    print(json.dumps({"baseline": isolated_experiment(0),
                      "cover_25_percent": isolated_experiment(25)}, sort_keys=True))
