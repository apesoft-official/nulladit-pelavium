# Counterbalanced scheduler resource replication — 3 December 2026

**RESEARCH ONLY — NOT DEPLOYED.** [NODSEL publication boundary](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic).

Original NULLADIT experiment, Apesoft Canada. Base 249fdda3c9b3dfb1061072916b348bca8d33ce34; exact fixture 986894daca38b04d421747d20d16f246e2a1c3ce. [GitHub Actions run 47199844667](https://github.com/apesoft-official/nulladit-pelavium/actions/runs/47199844667), job 144588112536, decoded logs: 59 tests in 0.557 s, OK. Reproduce using `python -m unittest discover -s tests -p test_scheduler_paired_resources.py -v`. Full suite: `python -m unittest discover -s tests -v`.

## Design and results

The prior resource benchmark ran all control repetitions first. This replication reuses the same fixture, warms both conditions once per workload, uses twelve different matched seeds, alternating which condition runs first (six of each). The control does not spend cover credits; it is not a policy alternative. Each recorded pair uses 24 genuine cells (low) or 288 (high), and 8 or 96 cover cells respectively in the cover condition. Every cell is 4096 bytes. All accounting invariants passed. Timing is descriptive, based on the process and performance clocks and medians [1,2]; no timing-dependent test threshold. Each pair's measured difference is retained in the job's JSON logs.

All values below are **cover minus genuine-only control**, medians and ranges across 12 pairs per workload, not confidence intervals.

| Workload | CPU median (ms) | CPU range (ms) | Wall median (ms) | Genuine-call p95 median difference (µs) | p95 difference range (µs) |
|---|---:|---:|---:|---:|---:|
| Low | 0.153244 | 0.135499–0.184149 | 0.153238 | 0.4425 | −0.365–8.469 |
| High | 1.905009 | 1.420801–2.873731 | 1.904968 | 0.615 | −5.188–6.900 |

High-activity CPU median differences were 1.906522 ms with control first and 1.897355 ms with cover first. All 24 paired CPU differences were positive. Genuine-call p95 differences have both signs; no universal latency increase or speedup is established. Application bytes remain exactly one third above the no-cover control; total 25% cover. This replication does not remeasure memory. Repeated seeds on one shared CI runner are not independent machines; warm-up and order balancing reduce but cannot eliminate confounding. No energy or hosting inference.

## Boundaries and legal input

Read AGENTS.md, CONSTITUTION.md and docs/legal/weekly-2026-11-29.md at the base revision. Only deterministic fixture data and aggregate timing/accounting are used, not live identifiers, traffic, packet capture, content or telemetry. The job retains synthetic seed and timing results in CI; no production data practice is added. Counsel must assess any future production metadata custody, lawful purpose, retention (including hosting logs), cross-border processing and interception questions before relevant integration. This is not legal approval.

No production source, crypto, policy, dependencies, contracts or reward mechanism changed. The scheduler resource results do not compare actual ratcheted delivery, encrypted history, network bytes, fragmentation, concurrency or persistent storage. Accounting alone has not demonstrated an incremental privacy benefit. The proposed deployment scaffold still fails closed. Full ordinary-message provider integration, compatibility tests and independent release review remain outstanding.

## References

1. Python Software Foundation. *time — Time access and conversions*. Python documentation, living technical reference, consulted 3 December 2026. https://docs.python.org/3/library/time.html — clock semantics.
2. Python Software Foundation. *statistics — Mathematical statistics functions*. Python documentation, living technical reference, consulted 3 December 2026. https://docs.python.org/3/library/statistics.html — median semantics.

The experiment, workload and interpretation are original NULLADIT research. No third-party endorsement or external experimental result is implied. Existing repository code is reused without adding dependencies.
