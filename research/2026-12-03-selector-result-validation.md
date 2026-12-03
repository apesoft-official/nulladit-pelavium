# Synthetic selector result validation — 3 December 2026

**RESEARCH ONLY — NOT DEPLOYED.** [NODSEL publication standard](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic).

Original NULLADIT engineering, Apesoft Canada. Fixture choice callbacks were checked for callability but their returned value was not validated before capacity reservation. A malformed selection could fail after admission or select a value outside the offered set. Freeze the offered sequence, validate the opaque result and membership before invoking the byte generators or reserving admission. No new randomness algorithm, cryptographic primitive, protocol, dependency, reward rule or cover budget change. Existing synthetic-reward scaffolding is outside the authorized release scope.

Base 93bd9672609d12691af06923cbd3f01f24b61767; implementation 8a7d8fea65538f0b7df0b70ba2bb44c31788f3df; regression 621de1a6362fec0880eef5dbe1f60818aa6181b2. [Hosted CI run 47154836088](https://github.com/apesoft-official/nulladit-pelavium/actions/runs/47154836088), job 144425895157, reported 50 tests in 0.294s, OK. Two new tests cover ten invalid return subcases across both directions, successful retry, and one mutation attempt. The test checks admission events, cover credit and byte-generator call counts; it does not guarantee that expiry retirement or external callback state is unchanged. The tuple adds temporary O(n) reference storage and membership validation adds O(n) time in the offered set; neither overhead has been benchmarked. This is a fixture contract check, not a cryptographic entropy assessment or sandbox for arbitrary callbacks.

No encrypted-wire or traffic-analysis experiment was performed in this pass. Aggregate byte accounting alone cannot change information available to a size observer if the emitted transcript is unchanged; this is a conditional observation, not a measurement of a deployed cryptothermal layer. Fixed 4096-byte research cells do not establish authenticated full-wire equivalence, fragmentation behavior or anonymity. No cost measurement is inferred from CI runtime.

Reviewed AGENTS.md, CONSTITUTION.md and docs/legal/weekly-2026-11-29.md. Only disposable synthetic tokens and bytes are used. No collection, retention, disclosure, monitoring or data-flow changes. Custody/control, applicable privacy law and cross-border processing remain questions for qualified Canadian counsel. No production authorization.

## References

- Python Software Foundation. *random — Generate pseudo-random numbers*, Python 3.12 standard library documentation (3.12 series, 2023; accessed 3 December 2026), section Functions for sequences, https://docs.python.org/3.12/library/random.html#random.choice. Source for the choice contract (an element from the supplied non-empty sequence), not evidence of cryptographic randomness. Implementation and regression are original NULLADIT work; no source copied.
