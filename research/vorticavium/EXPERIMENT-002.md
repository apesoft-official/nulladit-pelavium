# VORTICAVIUM — Experiment 02: Stochastic Expansion–Compression Hypothesis
December 1, 2026 (Pacific) · Research only · No deployment

## Prior result and provenance
Experiment 01 is already published at https://github.com/apesoft-official/nulladit-pelavium/blob/efc17bb5488bd5799007bdc53901c228b9d9a3f0/research/vorticavium/EXPERIMENT-001.md . Its exact private experiment commit was inspected: c594e34331ab727c1287057ebf572462406265a7. Fixed: mean 3.500, worst 7, early 3.500, late 3.500. Original accelerating: mean 4.578125, worst 15, early 7.500, late 1.5625. Workload-adaptive: mean 4.703, worst 14, early 4.125, late 6.562 (rounded historical report). Original acceleration reduced late exposure by 55.4% but worsened mean and worst exposure. Experiment 02 re-executes fixed and original accelerating baselines and asserts agreement with those prior results.

## Founder hypothesis
As the cryptographic wormhole lengthens, its effective passage narrows; each transfer follows an independently randomized acceleration/deceleration pattern so that the relatively slower interval need not always occur at formation, transit or collapse. Define L as cumulative authenticated independent refresh count (monotonic); W as an independently enforced remaining authorization width, not physical width, bandwidth or bits of security. A possible future model is W(L)=W0(L0/L)^alpha, capped by remaining data and bounded lifetime. Randomness should be generated from independent authenticated session secrets using reviewed cryptographic randomness in a real protocol. The current experiment uses a deterministic noncryptographic simulation PRNG, not a security mechanism. A random permutation of decreasing gaps permits local acceleration AND deceleration; it does not prove monotonically accelerating refresh frequency. Both endpoints must be online for V1; offline archives and persistent relay history storage are deferred. Abort on loss of authenticated endpoint liveness.

## Falsifiable experiment
64 slots, 8 independent refresh opportunities, refresh before payload, identical synthetic workload from experiment 01. Baselines: uniform [8,8,8,8,8,8,8,8], original [16,12,10,8,6,5,4,3], bounded accelerating [11,10,9,8,8,7,6,5]. Randomize the order of the bounded gaps with a seeded Fisher-Yates shuffle (LCG seed 0x51ac2026); 8192 draws, 6712 distinct schedules. This holds gap multiset, refresh count and duration fixed between bounded and stochastic. Exhaust all 64 compromise-release times for each draw. Exposure ends at next successful independent secret refresh or closure. Preselected target = max over release slots of mean exposure across schedules; full-schedule-aware target = average across schedules of maximum exposure. Assume no ongoing endpoint compromise and successful independent authenticated refresh. Lost-refresh scenario omits fourth event and continues traffic under old state; this is a stress-model assumption, not V1 policy.

Compression proxy: independently enforced, non-refillable batch authorization cap of 8 units initially, decreasing by ceil(8*(64-r)/64) at release slot r (minimum 1); hypothetical stolen capability exposure=min(time exposure, cap), one permission per slot. Compare without compression (cap 8) and fixed+compression control. This proxy models a restricted capability, not actual data throughput or plaintext confidentiality. Width is a progress-indexed surrogate, not yet L-dependent enforcement or cryptographic proof. Do not interpret the proxy as actual prevented attacks.

## Executed results
18 assertions passed in an isolated JavaScript execution. 8192 sampled schedules x 64 release slots = 524288 release cases per stochastic policy; reused across compressed and uncompressed controls.

| Policy | Mean time | Early | Late | Worst | Preselected target | Schedule-aware target | Mean exposed workload units | Mean capability proxy | Lost fourth mean | Lost fourth worst |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fixed | 3.500 | 3.500 | 3.500 | 7 | 7.000 | 7 | 6.969 | 3.500 | 4.500 | 15 |
| Original accelerating | 4.578 | 7.500 | 1.563 | 15 | 15.000 | 15 | 10.391 | 4.031 | 5.328 | 15 |
| Bounded accelerating | 3.719 | 5.625 | 2.188 | 10 | 10.000 | 10 | 7.094 | 3.656 | 4.719 | 15 |
| Stochastic | 3.719 | 4.065 | 3.309 | 10 | 6.996 | 10 | 7.212 | 3.656 | 4.712 | 20 |
| Stochastic + compression | 3.719 | 4.065 | 3.309 | 10 | 6.996 | 10 | 7.212 | 2.732 | 4.712 | 20 |
| Fixed + compression | 3.500 | 3.500 | 3.500 | 7 | 7.000 | 7 | 6.969 | 2.625 | 4.500 | 15 |

## Interpretation and limits
Stochastic scheduling reduces best preselected exposure about 30.0% vs deterministic bounded acceleration (10 to 6.996), but is effectively tied with fixed (7), and schedule-aware worst remains 10. Uniform release-time mean is unchanged by permutation of gaps: sum(g*(g-1)/2)/64. Fixed spacing minimizes this convex objective for equal gap totals. Compression reduces the hypothetical non-refillable capability proxy about 25.3% vs stochastic without compression, but does not reduce modeled plaintext exposure; fixed plus compression yields a better proxy (2.625). Randomization also sacrifices much of original late-stage benefit and one lost refresh can create a 20-slot window. The sample is not a proof of cryptographic unpredictability; a live observer may infer timing or select an attack adaptively. All costs are matched by event count only; no real CPU, bandwidth, entropy, memory, throughput, energy, or security measurement. No confidence claim about cryptographic strength. Next: secret-schedule leakage and adaptive adversary, authenticated liveness and refresh deadlines, actual non-refillable segment capabilities and fixed+compression comparison, matched resource benchmarks; test compression coupled explicitly to cumulative L rather than time surrogate. No production release.

## Technical grounding
The previous research report cites Gao, Jafferis and Wall (2017), https://doi.org/10.1007/JHEP12(2017)151, as a physical analogy only, and Perrin, Marlinspike and Schmidt, Signal Double Ratchet revision 4 (2025), https://signal.org/docs/specifications/doubleratchet/ , for fresh-secret recovery. No physical theorem or scientific novelty is asserted.

Private experiment commit: f89c13db4c9a86ec8ec34296a1ba6395aabc3393. Reproduce in private research checkout: node research/vorticavium/stochastic_experiment.mjs. Public report contains only synthetic aggregate results, no private operational information, credentials, implementation source or live data.
