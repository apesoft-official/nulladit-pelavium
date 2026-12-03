# Scheduler resource baseline — 3 December 2026

**RESEARCH ONLY — NOT DEPLOYED.** [NODSEL publication boundary](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic).

Original NULLADIT experiment, Apesoft Canada. Base 0afa17f8b5ad23c720c559c1638266b3b098148d; fixture f1cfb18abf92df6b660ffe72eaadc8a27a375443. Reproduce with `python -m unittest discover -s tests -p test_scheduler_resource_baseline.py -v` and run the complete regression with `python -m unittest discover -s tests -v`. [Exact fixture CI](https://github.com/apesoft-official/nulladit-pelavium/actions/runs/47189289821). No claim of a passing run until logs are checked.

## Design and falsifiable claims

Compare matched genuine-only accounting controls (no cover allocation calls, **not** a configuration or proposed policy change) against the existing messaging-only scheduler with the 25% cover budget spent. Eight disposable tokens; both directions; 4 or 48 groups of three genuine cells per direction; three deterministic seeds (11, 29, 47). Each group is admitted at a synthetic clock value within the existing 60-second window. Counts and actual serialized application lengths are checked independently of timing. A mismatch fails the regression.

Expected low-activity counts per run: 24 genuine and 8 cover; high: 288 genuine and 96 cover. Expected application bytes per run: low 98,304 genuine plus 32,768 cover; high 1,179,648 genuine plus 393,216 cover. These are cells, not delivered messages. No transport overhead is included.

Measure setup wall time separately; process CPU time and elapsed wall time over the admission loop; pooled nearest-rank p50/p95/p99 admission-call durations by cell type. Use a separate identical seeded run for peak traced Python allocation, including scheduler construction, to avoid tracing overhead in timed samples. Measurements follow Python clock and allocation API semantics [1,2]. They include test-loop overhead where specified and are machine-dependent. No timing threshold, energy inference, RSS estimate, throughput claim, or hosting-cost estimate. Three seeds are not independent hardware replicates. No statistical privacy claim follows from this experiment.

## Limits and subsequent work

This isolates a scheduler component only. No encryption, transport, browser, simultaneous users, offline/retry, history, persistent storage, fragmentation, delivery acknowledgements or candidate migration is measured. Existing Snowblindness is represented solely by the fixed-cell scheduler fixture; neither proposed cryptothermal singularity nor Aurora history is implemented by this fixture. A matched full-system comparison remains blocked by missing reviewed integration. The prior fixed-width size experiment remains separate; unchanged observables under accounting-only changes cannot establish added privacy. No production code or cover policy changed.

## Canadian-law engineering boundary

Read AGENTS.md, CONSTITUTION.md and docs/legal/weekly-2026-11-29.md at the base revision. Use only synthetic opaque tokens and bytes, print aggregate test metrics only, no real user identifiers or data, no network capture or content monitoring, and no live telemetry/retention changes. Production custody, metadata retention, third-party logs, cross-border data flows and any interception-like diagnostics still require separate review by qualified Canadian counsel. This is not legal approval.

## References

1. Python Software Foundation. *time — Time access and conversions*. Python documentation, standard library technical reference, living document (consulted 3 December 2026). https://docs.python.org/3/library/time.html — performance and process clock semantics, not evidence of NULLADIT performance.
2. Python Software Foundation. *tracemalloc — Trace memory allocations*. Python documentation, standard library technical reference, living document (consulted 3 December 2026). https://docs.python.org/3/library/tracemalloc.html — traced Python allocation semantics, not total system memory.

No external code copied or dependencies added; original test code under the repository's existing terms.
