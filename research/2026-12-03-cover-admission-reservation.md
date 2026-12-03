# Cover admission reservation — 3 December 2026 UTC

**RESEARCH ONLY — NOT DEPLOYED.** [NODSEL deployed-source policy](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic).

Original NULLADIT engineering (Apesoft Canada). Separate the read-only window-capacity check from the reservation using the existing deque. Validate generated cells and local authorization tokens before consuming capacity; a full window fails before generation. This corrects scheduler admission accounting, not cryptography, network anonymity, or financial policy.

## Evidence

Source `b3090e1fe4a4b9ff980812ba33c30395f36e162a`; tests `a2d49aa7259b51e8fd9706f3335ff6afe12ba1e2`. [GitHub Actions run 47070420678](https://github.com/apesoft-official/nulladit-pelavium/actions/runs/47070420678), job 144128101213: 35 tests passed in 0.281 s, including 16 invalid-generation scenarios spanning both directions and fresh/expired windows, and two capacity-before-generation cases. Valid recovery preserves one cover cell per three genuine cells in the exercised workloads. No change to the hard ceiling, wire format, cryptographic providers or reward eligibility.

The tests are single-process synthetic fixtures. Retirement is a separate state transition and may occur before admission; this is not a guarantee that every internal state remains unchanged on every failure. Concurrency, monotonic clock provenance, authenticated fragmentation, transport equivalence, restart continuity and deployed parity are not established. No additional privacy effect measured.

## Data and legal boundary

Reviewed AGENTS.md, CONSTITUTION.md and docs/legal/weekly-2026-11-29.md. Disposable tokens and bytes only; no live traffic, new telemetry, retention or financial activation. Production metadata custody and retention require qualified Canadian counsel and independent technical review.

## Reference

Python Software Foundation. *collections — Container datatypes*, Python 3.12 standard library documentation (Python 3.12 series, 2023; accessed 3 December 2026 UTC), https://docs.python.org/3.12/library/collections.html#collections.deque. Existing deque operations are standard-library behavior; the two-phase admission check and regression cases are original NULLADIT engineering. No external algorithm or code copied.
