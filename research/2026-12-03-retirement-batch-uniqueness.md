# Retirement batch uniqueness — 3 December 2026

**RESEARCH ONLY — NOT DEPLOYED.** See [NODSEL publication standard](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic).

Original NULLADIT engineering, Apesoft Canada. In the existing isolated model, decoy identity validation was scoped to a single cohort. A batch-local set now rejects repeated synthetic identities across the entire prepared retirement batch before any retirement state is committed. No new retained fields, cryptographic primitives, wire formats, financial rules or traffic budgets. Source 89b486d593b56e04256261060f59e83ffdfa1743; tests 35234496fe4b199b27dd414ff04ee14960d26df1; base d74da009ac3e574aa4499d5eb99f628f5dd61570.

Hosted [CI run 47130759266](https://github.com/apesoft-official/nulladit-pelavium/actions/runs/47130759266) directly reported 46 tests in 0.366 seconds, OK. One new test has four deterministic synthetic collision subcases, each checking unchanged retirement records, flags, coverage deadlines and counts, followed by a successful retry. The added set is temporary and scales with batch size; memory/latency not benchmarked. Scope is within a single prepared batch, not historical uniqueness, crash-atomic persistence, authenticated fragmentation, or traffic privacy. No additional concealment demonstrated.

Reviewed AGENTS.md, CONSTITUTION.md and docs/legal/weekly-2026-11-29.md. No real identifiers, message contents, telemetry, data retention or disclosure changes. Production custody, retention and cross-border responsibilities remain unresolved for qualified Canadian counsel. Existing synthetic-reward scaffolding remains outside the authorized release scope.

## Reference

Python Software Foundation. *Built-in Types*, Python 3.12 standard library documentation (3.12 series, 2023; accessed 3 December 2026), section Set Types — set, frozenset, https://docs.python.org/3.12/library/stdtypes.html#set-types-set-frozenset. Reference for set membership and distinct elements only; the batch validation and regression are original project engineering. No copied implementation or new dependency.
