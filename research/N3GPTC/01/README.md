# Study 01 · When does a second pulse protect a communication relationship?

**RESEARCH ONLY — NOT DEPLOYED.** Apesoft Canada · Programme founder Chad Dallas McDonald · 15 December 2026. [NODSEL](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic) is the separate deployed encryption reference.

Read the [working paper](PAPER.md) or [typeset PDF](N3GPTC-Study-01.pdf), [study plan](PROTOCOL.md), [direction experiment](order.md) and [cost and availability study](cost.md).

**Verdict for N3GPTC.** The strict hypothesis holds for one final-only, partially mixed target in the primary model. Expected leakage falls from 0.6528 to 0.0901 bits. Seeing the intermediate order eliminates this gain. Independent disclosure opportunities or repeated relationships can reverse the comparison. No average advantage from direction reversal was observed in either tested mixing model. These are mathematical and synthetic results. Independent review and operational validation are open.

## Reproduce locally

Use an unmodified checkout at a recorded revision. Run from the repository root with unoptimized CPython 3.12.16. Only the standard library is needed for the evidence. No accounts, network, participant records, services, keys or contracts are involved.

```sh
git rev-parse HEAD
cd research/N3GPTC/01
sha256sum -c SHA256SUMS
python3 -B verify.py
```

The verifier uses a temporary output directory, checks the adjacent public verifier if present, tests the convex comparison with fractions, runs a second calculation, rebuilds the simulation, deterministic cost counts and all 71 local-swap settings, and checks the archived timing arithmetic. It never treats wall time or CPU time as reproducible constants. A successful execution ends with a PASS line. For individual checks use a new directory.

```sh
python3 -B study.py rerun
python3 -B check.py rerun/results.csv
diff -ru data rerun
python3 -B order.py > reproduction.csv
cmp order.csv reproduction.csv
python3 -B cost.py --check cost.csv
python3 -B cost.py --pilot --check cost_pilot.csv
python3 -B cost.py > fresh.csv
python3 -B cost.py --check fresh.csv
```

Other Python versions can change seeded permutations or last-place arithmetic. Record differences before investigating. The optional PDF renderer uses ReportLab 4.4.10 and DejaVu fonts at the Linux path in [typeset.py](typeset.py). Run it in a disposable copy with `python3 typeset.py` to rebuild the PDF. It is separate from evidence generation.

## Data dictionary

| Artifact | Unit and interpretation |
|---|---|
| [results.csv](data/results.csv) | 424 model and scenario combinations. The grid and flag controls intentionally include the primary setting again. f counts visible identities, q is the hidden uniform shuffle probability, marker is the per-stage disclosure probability. skew and intermediate are indicators. Entropies and MI are in bits. TV and guess are fractions. |
| [paired_counts.csv](data/paired_counts.csv) | Joint frequency of hidden-operation counts and correct target-slot guesses for each comparator and full. These counts suffice to reconstruct every primary score contrast. Per-arm n is 32,768 matched episodes. |
| [sample.csv](data/sample.csv) | First 16 matched episodes in every arm. Read digit vectors as strings with leading zeroes. Inputs and outputs list recipient labels by slot. The two stage fields give traversal order. X and Y locate label 0 before and after mixing. Only outputs and schedule enter the primary observer view. |
| [contrasts.csv](data/contrasts.csv) | Positive differences mean the comparator leaks more than full. Bounds are simultaneous 95% Monte Carlo intervals for seven paired differences. The full-to-itself row is an algebraic zero. |
| [repeated.csv](data/repeated.csv) | Exposure probability and MI for a persistent target at q = 1. Points 1, 2, 4, 8 and 16 were supplemented with 3, 12 and 13 to locate crossings after initial inspection. Batches may share a pulse. |
| [order.csv](order.csv) | Exact averages over public entry points, teams and directions under local swaps. Each row describes one fixed visible group. |
| [cost.csv](cost.csv) and [pilot](cost_pilot.csv) | All timed repeats, traffic counts and simulated reliability. Results for the same fault trial are repeated across widths. Do not pool them as independent trials. |

The direct control exposes origin correspondence. Static, circular and rotating one-pulse arms share the same one-episode channel by design. Repeated, independent and disjoint paired controls isolate the second shuffle, changing the team and requiring disjointness. The final comparison changes the direction alone. Additional repeated-target and local-order results are exploratory.

## External replication request

Before viewing numerical outputs, state your observer, build a second implementation from Sections 3–4 and the [protocol](PROTOCOL.md), and record the commit, environment, dependency versions and prior. Compare exact primary metrics to 1e−8 absolute tolerance, including ties. Recheck the no-mixing and public intermediate controls, first-crossing batches, visibility assumptions, seed sensitivity and denominators for failed deliveries. Replicate on different hardware for timing. Include null findings and discrepancies.

A useful review report contains the reviewer’s relationship to the project, revision, procedure, substitutions, observed and expected results, discrepancies, limitations and whether the central inference follows. Share only synthetic evidence. This package includes project-generated checks. No independent replication is being claimed.

## Scope

No network capture, personal identifiers, instrumentation, real rewards, production integration or authenticated service verification. An observer's access to public schedules here is a mathematical assumption. A controller's input records are outside the primary model. Diagnostic columns in synthetic fixtures are not proposed public records of real relationships.
