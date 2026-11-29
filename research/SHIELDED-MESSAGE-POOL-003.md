# Shielded message pool experiment 003 — submission cover budget

**RESEARCH ONLY — NOT DEPLOYED. Messages only.** See [NODSEL](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic) for the designated deployed encryption reference.

The default target is 25% of total submission envelopes: one cover envelope per
three genuine envelopes, or 33⅓% extra submission bytes over a no-cover baseline.
The integer percentage is configurable from 0 to 50; bounded batches carry the
fractional budget remainder. No idle cover is sent. This is a deterministic
budget, not a stochastic traffic process or a full BSCA implementation.

Both classes use the same 1058-byte local frame (32-byte single-use fixture
grant, 2-byte TTL, 1024-byte opaque payload), parser, and pool submission method.
The fixture issues cover grants for fresh random sink scopes and never issues
retrieval grants for those scopes. Recipient-scoped retrieval excludes these
synthetic payloads; no reward or receipt interface is present. This does not
certify a production endpoint's authenticated dummy rejection or PoS exclusion.
A malicious fixture issuer can bypass this boundary. There is no network socket,
production encryption adapter, payment, mining, or new dependency.

Run from the research branch root:

    python shielded_cover_experiment.py
    python -m unittest discover -s tests -v

The default paired experiment uses 24 three-genuine-envelope batches per
condition on two logical simulated nodes (fresh pools per trial). It records
submission frame bytes and mean local processing and genuine completion times.
Expected frame totals: 72 genuine / 0 cover = 76176 bytes; 72 genuine / 24
cover = 101568 bytes. These exclude retrieval responses, network framing,
TLS, retransmission and scheduler delays. Timings are host-dependent, not
recipient latency or link throughput. Partial failures abort the experiment;
there is no retry or sustained admission model. Pool capacity, expiry, offline
clients and congestion need separate experiments.

Negative privacy experiment: for a known fresh 25% budget, genuine counts
0–4 produce observable submission counts 0, 1, 2, 4, 5 respectively. Each
count uniquely identifies its genuine count under this observer model. Random
ordering and equal lengths do not solve activity leakage. Repeated ciphertext
correlation from experiment 002 also remains. A relay sees its local scope
and grant mapping; random opaque fixture bytes do not establish ciphertext
indistinguishability. No operational anonymity or quantum-resistance claim.

The public November 29 hybrid messaging update reports an isolated private
fixture, not a PELAVIUM test or deployed encryption parity. Do not copy private
source or promote this experiment to NOMC/NODSEL. Next: independently reviewed
source-matched endpoint encryption, authenticated local dummy rejection,
explicit PoS exclusion, then isolated transport-level bandwidth, timing,
malicious relay and cross-poll tests. No new contracts or production activation.
