# Local retirement and enrollment verification — 3 December 2026

**RESEARCH ONLY — NOT DEPLOYED.** [NODSEL](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic) remains reserved for verified deployed source.

## Exact source evidence

Base commit `ab3c16da5cbdb01e8d6888adff53984d0f13dfe2`; test addition `9966ec51b4fd0acedf42980b4471569f8cc34c18`. No runtime changes in this pass. Direct GitHub cloning was unavailable (DNS resolution failed); the three source/test files for the previous retirement checks were reconstructed from connector-returned text and their Git blob IDs matched the repository exactly before execution. The new concurrency test was run locally and its committed blob independently read back and matched.

| File | Git blob SHA-1 |
| --- | --- |
| pelavium_v1.py | a8847990e0f8b1b38d44e27b7eb7f0120c04f77e |
| tests/test_retirement_record_integrity.py | 69d9ff0f8122f539a877b4caadcfd1fba3860583 |
| tests/test_retirement_enrollment_integrity.py | 4e85f935367ee8c8182da9216ed09e516e68867c |
| tests/test_enrollment_concurrency.py | 0fb5b1958abd32da22e4c9c98f5a7136abd782b7 |

In an isolated directory containing only these four Python files, using CPython 3.13.5, `python -m unittest discover -s tests -v` executed four test methods, all passed in 0.038 s. Combined log SHA-256: `69387f5f489f870f27bd33039c7c2afc48f6c2a258ecf5b461246227146abd24`. The earlier two-method run also passed in 0.002 s (log SHA-256 `6bf323f43fdb6c8ad1a53e0b59047c93af257af2ae574e28b7f1f114d25f8aaa`). These are targeted repository-source tests rather than stubs, not complete checkout or full-suite results.

## New regression evidence

The new tests use standard-library thread barriers and futures [1,2] to synchronize ordinary duplicate enrollment and retirement operations, and unit-test assertions [3]. Twelve trials with eight workers (96 renewal operations) preserved existing admission records and both directional counters. Twelve two-worker trials (24 operations) exercised renewal at the exact retirement deadline, with rejection and one retirement record. The two previous methods exercised four historical record collisions and four historical enrollment collisions; the latter also checked the 25% ceiling and absent reward authorizations in both directions. No new cryptography, data fields, privacy mechanisms, reward behavior or traffic changes. This is original NULLADIT regression design; no external source code copied. Thread scheduling is nondeterministic; barriers align the start, not every internal interleaving. Default CPython execution in one process is not proof of safety on free-threaded Python, other processes, persistent storage, or a distributed relay.

## CI boundary

Hosted run 47240258129 for the base commit completed with failure; job 144729705312 had null/empty steps and log retrieval returned 404 BlobNotFound. The cause remains unconfirmed. No hosted run for the test addition was returned at initial inspection. Local Python 3.13.5 differs from the workflow's Python 3.12. Full regression status remains unknown. No release approval or Frankfurt deployment follows.

## Legal and privacy boundary

Reviewed AGENTS.md, CONSTITUTION.md and docs/legal/weekly-2026-11-29.md. All values are disposable synthetic fixtures; no live accounts, capture, telemetry, content or added retention. Before production use, counsel must assess custody/control, linkability and retention/deletion, including backups and legal preservation. This note does not determine lawfulness or authorize release.

## References

[1] Python Software Foundation, *threading — Thread-based parallelism*, Python 3.13 Standard Library documentation (series first released 2024; living online reference), https://docs.python.org/3.13/library/threading.html#barrier-objects. Barrier synchronization and lock semantics.

[2] Python Software Foundation, *concurrent.futures — Launching parallel tasks*, Python 3.13 Standard Library documentation (series first released 2024; living online reference), https://docs.python.org/3.13/library/concurrent.futures.html#concurrent.futures.ThreadPoolExecutor. Executor scheduling and future result retrieval.

[3] Python Software Foundation, *unittest — Unit testing framework*, Python 3.13 Standard Library documentation (series first released 2024; living online reference), https://docs.python.org/3.13/library/unittest.html. Test discovery and assertions. All three sources consulted during this pass; references establish API semantics, not independent validation or endorsement of NULLADIT.
