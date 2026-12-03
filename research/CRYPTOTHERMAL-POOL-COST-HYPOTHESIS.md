# Cryptothermal Radiation over Snowblindness — pooled cost hypothesis

**RESEARCH ONLY — NOT DEPLOYED.** Production encryption reference: [NODSEL](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic).

Apesoft Canada / NULLADIT research, 2 December 2026 (Pacific local date).

## Hypothesis

Extend Snowblindness research with aggregate byte-cost accounting across genuine and synthetic ordinary ratcheted messaging. Compare shared pool resource expenditure against individually protected ratchet exchanges and dedicated VORTICAVIUM/Aurora history passages. A single observed transfer is not a population over which costs can be averaged. Pooling may amortize resource costs, but an arithmetic average does not change an observable trace or establish privacy. Ratcheting protects cryptographic state; it does not itself hide byte lengths. “Radiation”, “singularity” and “wormhole” are engineering metaphors, not physical claims.

## Prior project evidence (not a result of the proposed pool)

Apesoft Canada, *Ratchet candidate evidence*, GitHub Actions run 46892273096, 2 December 2026 UTC, private project CI, exact candidate cc2c1d37492a66868873b63db0750f002e9ea646. The private evidence was inspected for this research note; it is not independently audited or publicly reproducible. No private source or operational details are published here.

- All five jobs (native, gateway, Chromium, Firefox and WebKit) succeeded. The Chromium log explicitly records VORTICAVIUM passage-binding checks and 120 synthetic retrospective messages passing chained transfer, omission, tamper and expiry checks.
- The successor Aurora fixed-rate research experiment in that same log reports 64 training and 64 held-out observations across 16 classes. Held-out accuracy and majority baseline were both 6.25%, yielding zero measured observer advantage in that experiment. The modeled resource cost was 263,232 ciphertext bytes and 64 seconds per passage. These are not complete transport bytes or physical Internet measurements.
- These results support the feasibility of bounded history-transfer correctness and provide a cost comparison point. They do not prove pool-wide protection, ordinary-message singularities, anonymity, speedup, or deployment parity. VORTICAVIUM's earlier 90-second profile and the successor Aurora experiment must not be conflated.

Internal evidence locator: private project Actions run 46892273096, Chromium job 143499226088. Access restricted to authorized reviewers.

## Cost study (prospective)

Compare existing ratcheted Snowblindness, individual per-ratchet protection concepts, pooled aggregate accounting and dedicated history passage under matched synthetic message lengths, delivery counts, concurrency, retries, offline intervals and history sizes. Report complete application and transport bytes per successfully delivered genuine message, fixed versus recurring overhead, CPU time, peak memory, storage, latency percentiles, energy where measurable, and estimated hosting/egress expense with dated price sources or explicitly labeled assumptions. Include quiet and busy workloads and scale sensitivity. Report correctness and privacy evidence separately; lower cost alone cannot authorize adoption.

For equal-size envelopes with exactly 25% cover by count, application-envelope bytes increase by one third relative to genuine-only traffic, excluding other overhead. This is arithmetic, not a new benchmark. The older public 4,096-byte model and private research frames are distinct profiles. Do not compare raw sizes as if they represent identical transport paths. Retain the existing 25% off-chain research budget, no cover rewards, bounded recipient access and expiry. No new financial mechanisms.

## Evidence and privacy boundaries

Use disposable synthetic workloads and aggregate resource accounting only; no live per-user metadata, content inspection, identities or unrestricted pool access. Record uncertainty, negative results, and distinguish measured costs from projections. Independent cryptographic and privacy review, actual provider interoperability and isolated staging remain release requirements. This note specifies research questions, not an implementation or release approval.

Read AGENTS.md, CONSTITUTION.md and docs/legal/weekly-2026-11-29.md before drafting. Production data minimization, retention, cross-border processing and any applicable interception or disclosure obligations require qualified Canadian counsel. No new data collection is authorized.

## References

1. Apesoft Canada. *Ratchet candidate evidence*. 2 December 2026 UTC. GitHub Actions (private internal project CI), run 46892273096, Chromium job 143499226088. Verified internal primary evidence; no DOI. Results above are project-generated, not peer-reviewed.
2. Apesoft Canada. [Snowblindness: Pooled Envelopes and Cover Traffic](../SNOWBLINDNESS.md). PELAVIUM public research documentation, accessed 2 December 2026 Pacific. Existing pool hypothesis and limitations.
3. Apesoft Canada. [PELAVIUM v1 Shielded Pool](../PELAVIUM-V1-SHIELDED-POOL.md). PELAVIUM public research documentation, accessed 2 December 2026 Pacific. Existing research budget and model, not production.

The pool-wide cost hypothesis and proposed comparison are original NULLADIT research; no third-party endorsement is implied.


## Controlled negative result — 2 December 2026 Pacific

The original NULLADIT experiment in [test_cryptothermal_trace_control.py](../tests/test_cryptothermal_trace_control.py) compares the existing pool against the same pool plus passive aggregate accounting. The source is pinned at e0891e6f4faee04e1771676d555eb89615578ee6; [CI run 47037812545](https://github.com/apesoft-official/nulladit-pelavium/actions/runs/47037812545) completed successfully (27 tests, including both new controls).

- 32 paired synthetic workloads across two directions; each emits 120 genuine and 40 cover cells. Matched random seeds within pairs, disjoint fixture seed groups for calibration and holdout. The digest of the ordered emitted application bytes and the shuffled length/label samples matched in all 32 pairs.
- 2,560 calibration cells and 2,560 held-out cells per arm, with 1,920 genuine and 640 cover in each split. The empirical total variation distance between the held-out genuine and cover application-cell length distributions was exactly zero. Every cell was 4,096 bytes.
- The held-out size-only majority classifier attained 75% raw accuracy, the genuine-only prior baseline, and 50% balanced accuracy. The absolute improvement over the prior baseline was zero percentage points in both arms. The artificial unequal-length positive control attained 100% accuracy and total variation distance 1.
- Application byte cost remained 655,360 bytes per workload, or 16,384/3 bytes per genuine cell; no extra serialized bytes were emitted by accounting. These are application cells, not complete transport frames or successfully delivered messages.

**Interpretation:** this is a negative result for passive accounting as an independent concealment mechanism. If the accounting layer leaves the observation unchanged, any decision based on that observation also has unchanged performance. The matched-trace test supports this identity for these fixtures. The exact equality of fixed application lengths is a construction property, not a statistical anonymity result. Held-out cells are grouped by synthetic workload and not independent real-world observations; a conventional independent-cell confidence interval would be misleading. Timing, fragmentation, transport overhead, delivery, endpoint behavior, and other metadata remain outside this experiment. The positive control verifies the evaluation can detect a deliberately artificial size difference; it is not a test of a real protocol.

Privacy and legal boundary: the experiment uses disposable synthetic tokens, generated bytes, local fixture labels, lengths and digests, with aggregate results only printed. No live observation or new collection, production logging, reward, or deployment is authorized. Reviewed AGENTS.md, CONSTITUTION.md and the 29 November Canadian-law note; qualified counsel must review real-world data flows, retention and any interception concerns before expanding collection.

Attribution: experimental design, paired comparison and results are original NULLADIT project research, not an external study. For the separate hybrid-cryptography review, National Institute of Standards and Technology, *Module-Lattice-Based Key-Encapsulation Mechanism Standard*, FIPS 203, 13 August 2024, https://doi.org/10.6028/NIST.FIPS.203, specifies final ML-KEM, not the entire hybrid handshake or traffic-privacy protocol. The NIST publication page https://csrc.nist.gov/pubs/fips/203/final was consulted 2 December 2026. No claim that this Python pool fixture implements or validates ML-KEM is made. No new dependency or third-party implementation was introduced.


## Opaque admission boundary — 3 December 2026 UTC

Original NULLADIT defensive regression: [test_pool_frame_admission.py](../tests/test_pool_frame_admission.py), exact tested revision [`74a533b`](https://github.com/apesoft-official/nulladit-pelavium/commit/74a533b59bc743cff096a7c0b829ee7510b8a8d0), [CI run 47045966274](https://github.com/apesoft-official/nulladit-pelavium/actions/runs/47045966274), 29 tests passed, including two new test methods. Across both directions, twelve noncanonical lengths and two wrong input types were rejected; rejected length cases left accounting, eligibility deadline and event state unchanged. Six canonical opaque cells and two cover cells were admitted; cover remained 25% by count. The separate multi-cell check rejects a concatenated input and demonstrates that accepting two independent cells is not equivalent to delivering one authenticated multi-frame message.

This is a regression of the existing public scheduler, not a new transport protocol. A future versioned transport needs authenticated fragmentation/reassembly, bounded recipient scope, explicit version agreement, durable endpoint ratchet-state continuity, rollback and offline delivery evidence. No conclusion about full transport lengths, message-level cover equivalence, cross-version interoperability, actual encryption or deployment follows from this test. No private source is included. The public pool profile is research only and not a production dependency of NOMC or NODSEL.

Provenance: Apesoft Canada, *PELAVIUM v1 Shielded Pool*, project research documentation, [public source](../PELAVIUM-V1-SHIELDED-POOL.md); this admission test is original project work. For the distinction between KEM and complete messaging protocol, National Institute of Standards and Technology, *Module-Lattice-Based Key-Encapsulation Mechanism Standard*, FIPS 203, 13 August 2024, https://doi.org/10.6028/NIST.FIPS.203, [primary publication](https://csrc.nist.gov/pubs/fips/203/final), checked 3 December 2026 UTC. FIPS 203 specifies ML-KEM, not this framing test. No new dependency or copied implementation. Reviewed AGENTS.md, CONSTITUTION.md and the 29 November legal note: synthetic byte arrays and local counters only, no production identifiers or collection, no reward changes; real-world collection, retention and cross-border obligations remain counsel questions.


## Admission-state correction — 3 December 2026 UTC

Original NULLADIT engineering correction: [source commit bf31c866](https://github.com/apesoft-official/nulladit-pelavium/commit/bf31c866cb8f52b58174e0bd5beb73e0ac2fe1bd) moves eligibility renewal after successful capacity admission, with retirement checked before capacity reservation. Previously a full-window rejection could extend the token's coverage deadline despite no cell being emitted. The correction is confined to the existing research scheduler's ordinary-cell admission; no financial, cryptographic, transport or production policy change.

[Exact tested revision 87ba9d4a](https://github.com/apesoft-official/nulladit-pelavium/commit/87ba9d4a5d6fad82f4ad958fa44c98258339a485), [CI run 47052876998](https://github.com/apesoft-official/nulladit-pelavium/actions/runs/47052876998), completed successfully: 31 tests in 0.315 seconds (suite wall time, not network latency). Two new regression methods verify six full-window rejections across both directions leave both directions' eligibility deadlines, totals, counters, available cover and event queues unchanged; admission resumes after the 60-second window. A retired token was rejected in both directions without reserving capacity. The existing 25% ceiling is preserved. The tests do not establish message-level delivery, cryptographic authenticity, fragmentation, privacy improvement, concurrency safety or deployment readiness. Additional tests remain necessary for other failure paths and actual provider integration.

Provenance: Apesoft Canada, *PELAVIUM v1 Shielded Pool*, public project research documentation, [source](../PELAVIUM-V1-SHIELDED-POOL.md), accessed 3 December 2026 UTC. The admission-state correction and tests are original project contributions; no new external algorithm, dependency or copied code. Reviewed AGENTS.md, CONSTITUTION.md and the 29 November 2026 Canadian-law engineering note. Tests use synthetic registration tokens, fixed-size byte arrays and transient counters; only aggregate test results are printed. No new collection or retention of live data, reward activation, or legal approval. Real-world retention and controller/jurisdiction questions remain for qualified counsel.

Aurora compatibility remains a separate release question: the public scheduler cannot authenticate or reconstruct multiple cells into a ratcheted message. Keep ordinary-message singularity work outside the current history-transfer release unless a reviewed interface incompatibility requires a change. No deployed parity claim.
