# Scheduler fixture configuration integrity — 3 December 2026

**RESEARCH ONLY — NOT DEPLOYED.** See [NODSEL publication standard](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic).

Original NULLADIT engineering, Apesoft Canada. Explicit invalid fixture sources previously fell through truth-value defaults or were accepted until first use. Defaults now apply only to None; directional source mappings are copied and checked for exact keys, distinct object identities and callable choice methods. Byte-source hooks are validated as callable without invoking them. This is ordinary configuration validation, not cryptographic-provider certification. No changes to entropy algorithms, wire format, traffic budget, recipient access, rewards or release policy.

Base b486f808925838fe78ac5b24b20377661c3696b4; implementation 78abcfc4ebb5492d46e7d789bf306ababe5c0871; tests 1afba7c3eff36bcd2546ef8d9724e20b84cfd49a. [Hosted CI run 47144350946](https://github.com/apesoft-official/nulladit-pelavium/actions/runs/47144350946), job 144388138963, reported 48 tests in 0.370 seconds, OK. Two new tests include 22 invalid configuration subcases plus explicit false-valued callable preservation, caller mapping mutation isolation and distinct default objects. The copy is shallow; this does not prove random-source independence, entropy quality, or protection against mutation of the injected objects themselves. The hooks are isolated fixture configuration, not an approved production cryptographic provider. No additional concealment demonstrated. No latency, full transport or resource-cost experiment performed in this pass.

Reviewed AGENTS.md, CONSTITUTION.md and docs/legal/weekly-2026-11-29.md. No real identifiers, content, telemetry, retention or disclosure changes. Production custody, retention and cross-border obligations still need qualified Canadian counsel. Existing synthetic-reward scaffolding remains excluded from the authorized release scope.

## References

- Python Software Foundation. *Built-in Types*, Python 3.12 standard library documentation (3.12 series, 2023; accessed 3 December 2026), sections Truth Value Testing and Boolean Operations, https://docs.python.org/3.12/library/stdtypes.html#truth-value-testing. Source for distinction between omitted and false-valued inputs.
- Python Software Foundation. *Built-in Functions*, Python 3.12 standard library documentation (3.12 series, 2023; accessed 3 December 2026), callable(), https://docs.python.org/3.12/library/functions.html#callable. Source for structural callable validation, not proof that invocation succeeds. Project validation and tests are original engineering; no implementation copied or dependency added.
