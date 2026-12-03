# Retirement batch integrity — 3 December 2026

**RESEARCH ONLY — NOT DEPLOYED.** See [NODSEL publication standard](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic).

Original NULLADIT engineering, Apesoft Canada. Prepare the complete retirement batch before updating participant flags and cohort records, under the existing instance-local scheduler lock. Failure in the second synthetic cohort must leave the first uncommitted; retry and unexpired-participant cases are covered by the new regression module. Source 2f2cabb0e863186255859608e5d8f578add9944c; tests 601bac8b5c5bf8ce3af53bf0c9b4f887386bed95. Base 813bad393661b4c840f670d90ffdf7a8f952c28c. This records test intent, not CI success. Scope is ordinary generator/validation failure, not crash-atomic durable storage, memory exhaustion, or arbitrary reentrant callback behavior. Temporary staging costs memory proportional to the batch; not benchmarked. No change to cryptographic construction, wire format, 25% cover ceiling, reward rules or production deployment.

AGENTS.md, CONSTITUTION.md and docs/legal/weekly-2026-11-29.md reviewed. Tests use deterministic disposable synthetic tokens only; no production identifiers, data collection, retention policy, telemetry or disclosure changes. Actual production custody, retention, and cross-border responsibilities remain questions for qualified Canadian counsel. Existing research-only reward scaffolding is not an approved release component; no reward activation or financial changes.

## Reference

Python Software Foundation. *threading — Thread-based parallelism*, Python 3.12 standard library documentation (3.12 series, 2023; accessed 3 December 2026), RLock objects, https://docs.python.org/3.12/library/threading.html#rlock-objects. Reference for existing lock semantics only; batch validation and synthetic regression tests are original project work. No new dependencies or copied implementation. No claim of additional traffic privacy.
