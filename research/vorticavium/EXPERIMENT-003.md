# VORTICAVIUM — Experiment 003: Stochastic Cryptographic Capacity
December 1, 2026 Pacific · research only

Founder hypothesis: randomly assign each independently authenticated online-only passage a refresh budget within bounded limits, in addition to randomized acceleration and compression, to conceal the number and timing of remaining refreshes. Budget secrecy is not cryptographic strength; an observer may infer activity and a compromised endpoint may know the plan. Keep V1 fixed-rate/evenly spaced. No stochastic research promotion into NODSEL or live protocol.

Method: 10,000 synthetic passages per policy; 64 slots, budgets 6 through 10 equally represented (2,000 each), average exactly eight; deterministic noncryptographic simulation PRNG seed 0x73a2026. Compare fixed eight evenly spaced; variable count with balanced gap multiset shuffled; variable count with randomly redistributed gaps; fixed eight with randomly redistributed gaps. Gaps bounded 4–12 slots. Each policy enumerates all 64 compromise-release positions, assuming independent authenticated refresh before payload and no continuing endpoint compromise. Compression proxy same as experiment 002, not plaintext protection. Lost fourth refresh stress case assumes continued old-state traffic, not proposed release policy. Event count is only a resource proxy; no actual CPU, bandwidth, memory, cryptographic strength, or traffic concealment measured.

| Policy | Mean time | Worst time | Blind target | Full-schedule-aware mean worst | Compressed capability | Mean exposed workload | Lost fourth mean | Fraction with gap >8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Fixed evenly spaced | 3.500 | 7 | 7.000 | 7.000 | 2.625 | 6.969 | 4.500 | 0 |
| Variable balanced | 3.641 | 10 | 7.269 | 7.800 | 2.710 | 6.922 | 4.742 | 0.400 |
| Variable jitter | 3.882 | 11 | 7.280 | 10.095 | 2.769 | 7.482 | 4.975 | 0.9805 |
| Fixed budget jitter | 3.811 | 11 | 7.029 | 10.290 | 2.754 | 7.392 | 4.795 | 1.000 |

21 assertions executed successfully in isolated JavaScript. 640,000 compromise-release cases per policy. Reproduce: node research/vorticavium/capacity_experiment.mjs on private research branch. Private implementation reference: commit 0f9db2d4fd438d9f4e2710163652509ff527fe92 (not public source). Variable balanced reduces exposed workload by about 0.68% on this one synthetic workload but worsens uniform-time mean, worst and blind-target exposure; this is not a robust win. Six/seven refreshes cannot cover 64 slots with gaps <=8: N<=B*G is necessary. If minimum eight is required, randomized budgets exceeding eight necessarily raise average event cost unless duration/work changes. Next test bounded variable duration, equal delivered bytes, completion, throughput, real costs and independent held-out workloads, against fixed plus identical compression. Do not equate aborts or shortened transfers with successful protection.

V1: both devices online, fixed-rate evenly spaced refresh policy, independent authorization, no offline archive, abort on loss of authenticated liveness, no variable budget or random acceleration. Existing staging manifest labels profile vorticavium-fixed-rate-v1 and 90-second lease; that alone does not prove uniform actual cryptographic refresh intervals. Require measured schedule and integration tests before claiming deployment. No production promotion authorized.
