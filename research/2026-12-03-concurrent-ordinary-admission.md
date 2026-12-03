# Concurrent ordinary scheduler admission — 3 December 2026 UTC

**RESEARCH ONLY — NOT DEPLOYED.** [NODSEL deployed-source standard](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic).

Original NULLADIT engineering (Apesoft Canada). Source review of parent `d8200f6ae8a8395ed34ef2082dfda97baa319840` identifies a check-then-reserve interval between reading available cover credit and updating the counters. Concurrent ordinary callers may observe the same credit. Serialize ordinary scheduler operations with an instance-local reentrant lock so nested eligibility and accounting calls can complete in the same critical section. The test scenarios exercise eight competing callers for one remaining cover credit or one remaining window slot, in both directions. Source commit `87cfb3098dd0a377aa48934e27fe909150861dad`; tests `e5e1fb4ada66dd5dc3617fad3398f75d89128a08`. No reward eligibility or reward activation change. Tests are committed for CI; this note makes no assertion that they have passed.

Scope: one in-memory Python scheduler instance, trusted non-reentrant fixture generators, ordinary admission and reads through public methods. No claim about direct field mutation, callback re-entry, reward-ledger concurrency, multi-process state, crash recovery, durable replay prevention, authenticated fragmentation, crypto interoperability, latency or metadata privacy. Holding the lock during generation can introduce contention; measure it before integration. The 25% ceiling and wire format are unchanged by design.

Data/legal boundary: reviewed AGENTS.md, CONSTITUTION.md and docs/legal/weekly-2026-11-29.md. Disposable byte fixtures and synthetic tokens only; no new personal data, telemetry, retention or financial operation. Production scheduling, metadata custody and retention remain subject to review and qualified Canadian counsel.

## References
- Python Software Foundation. *threading — Thread-based parallelism*, Python 3.12 standard-library documentation (3.12 series, 2023; accessed 3 December 2026 UTC), https://docs.python.org/3.12/library/threading.html#rlock-objects. Reentrant lock semantics only.
- Python Software Foundation. *functools — Higher-order functions and operations on callable objects*, Python 3.12 standard-library documentation (3.12 series, 2023; accessed 3 December 2026 UTC), https://docs.python.org/3.12/library/functools.html#functools.wraps. Wrapper metadata preservation only.

The lock placement and synthetic regression scenarios are original NULLADIT engineering, not a borrowed privacy or cryptographic construction. No external code copied or dependency added.
