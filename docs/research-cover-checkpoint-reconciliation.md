# Directional cover-budget checkpoint reconciliation — research only

**RESEARCH ONLY — NOT DEPLOYED.** [NODSEL](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic) records actual deployed encryption.

Original NULLADIT synthetic accounting extension to base d10569dd373db83064e0d23e30f9ca611b2df92a. Cumulative, single-epoch checkpoints count genuine and cover application envelopes separately in each direction. Fixed positive application-cell sizes are assumptions, not measured hybrid ciphertext. For each direction, C/(G+C) <= 1/4 (when nonempty) iff C <= floor(G/3). The check applies to cumulative counts, not arbitrary time windows: cover credits may carry across idle or offline intervals. A network-wide 25% total can conceal a directional violation. A valid final checkpoint cannot establish valid preceding checkpoints. The model rejects decreasing counters, changed sizes, zero sizes and empty inputs. The validator does not prove between-checkpoint ordering, actual transmission, recipient authorization or privacy; it does not change scheduler policy or support alternative budgets. The pre-existing generic Counts and DeliveryCost remain unchanged for separately labeled cost models.

## Local evidence

Python 3.13.5, disposable four-file fixture, original three files matched pinned Git blob identifiers before modification. Baseline delivery-cost tests 4/4 passed. After extension: `python -B -m unittest discover -s tests -v`, 10/10 passed in 0.009 s, including six new tests. Exhaustive bounded grid of 784 cumulative states (genuine 0–6 and cover 0–3 independently in each direction): 144 allowed, 640 rejected, matching an independently expressed exact rational ratio oracle. Two counterexamples show pooled 25% can conceal a directional violation; two show final valid totals can conceal an invalid earlier recorded checkpoint. Synthetic five-checkpoint carryover ends at nine genuine and two cover cells, 45,056 application bytes, with one unused discovery credit. No real traffic or hybrid overhead measured. These are finite deterministic checks, not statistical evidence or a cryptographic proof.

Tested new source blob 3e0bfb5e5f7ecbfc2eebedc485f49a2c66059b28; new tests blob 9cb0bb55ef33efdc6c1eb95cf15ef5e8dc292601. Existing accounting blob efc646cfa3532a4bf4a882c8716c19e3939b24f7, existing delivery tests cecdaf6c4134e481b8f8de16d5c98b697138ff66. Full regression suite not executed; direct clone DNS failure and previous hosted run 47277464775 returned failed research job with no diagnostic steps or logs URL.

## Legal and release boundary

Reviewed AGENTS.md, CONSTITUTION.md and docs/legal/weekly-2026-11-29.md. Only synthetic aggregate counts are used, no live monitoring or personal data, no changes to retention, legal-request handling, telemetry, reward rules or production transport. Counsel must assess actual production metadata custody, purposes and retention across nodes; this is not legal approval. No new dependencies, cryptographic construction, release approval or deployment. Existing source and attribution remain intact.

## References

1. Python Software Foundation (institutional author), *dataclasses — Data Classes*, Python 3.12 documentation (3.12 release series, 2023; maintained), official Python documentation, https://docs.python.org/3.12/library/dataclasses.html. Existing Counts and DeliveryCost use its dataclass interface.
2. Python Software Foundation (institutional author), *fractions — Rational numbers*, Python 3.12 documentation (3.12 release series, 2023; maintained), official Python documentation, https://docs.python.org/3.12/library/fractions.html. Exact arithmetic for the independent ratio oracle; checkpoint rules, bounded grid and experiment are original NULLADIT work. No endorsement implied.
