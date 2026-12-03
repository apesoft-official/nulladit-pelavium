# Ordinary scheduler clock order — 3 December 2026 UTC

**RESEARCH ONLY — NOT DEPLOYED.** [NODSEL deployed-source standard](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic).

Original NULLADIT engineering (Apesoft Canada). The existing rolling admission window removes expired timestamps from the front of a deque, which assumes admitted timestamps are nondecreasing. Explicit injected times previously needed only to be finite; backward values could violate that invariant. Reject backward ordinary admission timestamps relative to the last admitted event in the same direction before making any ordinary admission changes, permitting equal timestamps. The default clock remains Python's monotonic clock [1]. Source commit `132f37fa36e36c91cf64642aa1a164c3368e9b17`; synthetic regression commit `ab0c967e918a62ec3df7666b9acc16db34ee1d5b`. Tests cover backwards real and cover admission in both directions, unchanged participant and window accounting on rejection, and the exact rolling-window expiry boundary. This note does not assert CI has passed.

Scope: ordinary admissions within one in-memory instance, not global cross-direction time continuity, clock validation of unrelated methods, callback re-entry, persistence, restart, transport latency, or a new privacy construction. The 25% accumulated cover ceiling is unchanged. No reward-policy or cryptographic change. The model's fixed cells are not evidence of complete encrypted wire parity. The change does not establish PELAVIUM/Aurora interoperability or deployment readiness.

Data/legal boundary: reviewed AGENTS.md, CONSTITUTION.md and docs/legal/weekly-2026-11-29.md at the inspected research revision. Only synthetic opaque tokens, byte fixtures and injected timestamps are used. No new collection, retention, production diagnostics, disclosure or financial operation. Counsel review remains necessary for real operational metadata, custody and retention.

## References
[1] Python Software Foundation. *time — Time access and conversions*, Python 3.12 standard-library documentation (3.12 series, 2023; accessed 3 December 2026 UTC), https://docs.python.org/3.12/library/time.html#time.monotonic. Source for monotonic clock semantics only; admission invariant and regression design are original NULLADIT engineering. No external source code copied or dependency added.
