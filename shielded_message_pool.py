"""RESEARCH ONLY — NOT DEPLOYED. In-memory message-pool experiment.

No network, wallet, payment, mining, logging, or decryption interface.
The fixture harness provisions grants locally; never expose grant() remotely.
Only accept already authenticated-encrypted, fixed-size opaque envelopes.
"""
from dataclasses import dataclass
from hashlib import sha256
from secrets import token_bytes, SystemRandom
from threading import Lock
from time import monotonic

SLOT_BYTES = 1024
WIDE_SLOT_BYTES = 16384
SLOT_PROFILES = (SLOT_BYTES, WIDE_SLOT_BYTES)
BATCH_SLOTS = 4
MAX_TTL = 300
MAX_GRANTS = 256
MAX_ENVELOPES = 128
MAX_REPLAY = 256
TOKEN_BYTES = 32

@dataclass
class _Grant:
    scope: bytes
    purpose: str
    expires: float
    spent: bool = False

class ShieldedMessagePool:
    """A single simulated node; not a private-information-retrieval protocol."""

    def __init__(self, clock=monotonic, replay_ledger=None, *, slot_bytes=SLOT_BYTES):
        if type(slot_bytes) is not int or slot_bytes not in SLOT_PROFILES:
            raise ValueError("unsupported fixture slot profile")
        self._slot_bytes = slot_bytes
        self._clock = clock
        self._replay_ledger = replay_ledger
        self._lock = Lock()
        self._domain = token_bytes(TOKEN_BYTES)
        self._grants = {}
        self._envelopes = {}
        self._replay = {}
        self._random = SystemRandom()

    @property
    def slot_bytes(self):
        """Fixed per-node profile; never selected by an incoming envelope."""
        return self._slot_bytes

    def _digest(self, token):
        return sha256(b"pelavium-fixture-grant-v1" + self._domain + token).digest()

    def _prune(self, now):
        self._grants = {k: v for k, v in self._grants.items() if v.expires > now}
        self._envelopes = {k: v for k, v in self._envelopes.items() if v[2] > now}
        self._replay = {k: v for k, v in self._replay.items() if v > now}

    def grant(self, scope, purpose, ttl):
        """Trusted synthetic provisioning only; wallet control is not authority."""
        if type(scope) is not bytes or len(scope) != TOKEN_BYTES:
            raise ValueError("invalid opaque scope")
        if purpose not in ("submit", "retrieve") or type(ttl) is not int or not 1 <= ttl <= MAX_TTL:
            raise ValueError("invalid grant")
        with self._lock:
            now = self._clock()
            self._prune(now)
            if len(self._grants) >= MAX_GRANTS:
                raise OverflowError("grant capacity")
            token = token_bytes(TOKEN_BYTES)
            digest = self._digest(token)
            if digest in self._grants:
                raise RuntimeError("grant collision")
            self._grants[digest] = _Grant(scope, purpose, now + ttl)
            return token

    def _consume(self, token, purpose):
        if type(token) is not bytes or len(token) != TOKEN_BYTES:
            raise PermissionError("request denied")
        grant = self._grants.get(self._digest(token))
        if grant is None or grant.spent or grant.purpose != purpose:
            raise PermissionError("request denied")
        grant.spent = True
        return grant.scope

    def submit(self, token, envelope, ttl):
        """One grant, one attempt; never returns a pool digest or selector."""
        if type(envelope) is not bytes or len(envelope) != self.slot_bytes:
            raise ValueError("invalid envelope size")
        if type(ttl) is not int or not 1 <= ttl <= MAX_TTL:
            raise ValueError("invalid envelope retention")
        with self._lock:
            now = self._clock()
            self._prune(now)
            scope = self._consume(token, "submit")
            digest = sha256(envelope).digest()
            if digest in self._replay:
                raise PermissionError("request denied")
            if (len(self._envelopes) >= MAX_ENVELOPES or len(self._replay) >= MAX_REPLAY
                    or sum(v[0] == scope for v in self._envelopes.values()) >= BATCH_SLOTS):
                raise OverflowError("submission capacity")
            if self._replay_ledger is not None:
                # Commit a durable reservation before accepting an envelope.
                self._replay_ledger.reserve(digest)
            self._envelopes[digest] = (scope, envelope, now + ttl)
            # Tombstones survive envelope expiry for a bounded replay horizon.
            self._replay[digest] = now + MAX_TTL

    def retrieve(self, token):
        """Recipient scope comes from the one-use grant, never caller input."""
        with self._lock:
            now = self._clock()
            self._prune(now)
            scope = self._consume(token, "retrieve")
            slots = [v[1] for v in self._envelopes.values() if v[0] == scope]
            slots.extend(token_bytes(self.slot_bytes) for _ in range(BATCH_SLOTS - len(slots)))
            self._random.shuffle(slots)
            return tuple(slots)

    def expire(self):
        """Local maintenance only; deliberately no pool-wide statistics API."""
        with self._lock:
            self._prune(self._clock())
            if self._replay_ledger is not None:
                self._replay_ledger.expire()
