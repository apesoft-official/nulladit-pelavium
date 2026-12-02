# VORTICAVIUM — Experiment 005: Bounded Event Horizon and Repeated Observations

Experimental research, not deployed. December 1, 2026 Pacific.

## Scientific inspiration

M. S. Morris and K. S. Thorne, Wormholes in spacetime and their use for interstellar travel, American Journal of Physics 56, 395–412 (1988), https://doi.org/10.1119/1.15620 : a traversable throat must avoid a horizon that prevents two-way passage and must address stability. Cryptographic analogy: permit authorized transit while separating retirement of secrets and permissions from the live passage.

P. Gao, D. L. Jafferis and A. C. Wall, Traversable wormholes via a double trace deformation, JHEP 2017, 151, December 28, 2017, https://doi.org/10.1007/JHEP12(2017)151 : a boundary interaction renders a theoretical bridge traversable under specified assumptions without violating causality. Analogy: authenticated participation of both endpoints gates the passage.

S. W. Hawking, Particle Creation by Black Holes, Communications in Mathematical Physics 43, 199–220 (1975), https://doi.org/10.1007/BF02345020 : quantum effects permit thermal emission. Analogy: inaccessible content need not imply absence of observable signals. No physical or security equivalence is asserted. E. Rescorla, TLS 1.3, August 2018, RFC 8446 section 5.4, https://www.rfc-editor.org/rfc/rfc8446.html : record padding and cover traffic provide relevant engineering precedents.

## Hypothesis and design

Separate internal collapse (stop authorization and destroy ephemeral secrets where possible) from externally observable cessation. For admitted sessions, reserve a bounded public envelope of constant-sized encrypted records, with authenticated real outcomes inside and state-independent dummy traffic after internal completion. No history payload after collapse; no extension of permission or retention. An authenticated endpoint must distinguish success, abort and cover traffic. Do not require a disconnected endpoint to remain online; a disconnect can expose availability and defeats full concealment. Relay operators remain untrusted, and their own private observations are not hidden by shaping their output.

## Executed experiment

Four equally likely synthetic classes, separate seeded training and held-out test sets (4,000 sessions each per condition), 1/4/16 repeated observations. Features: observable count, total bytes, quantized mean timing, outbound count. Seeded synthetic jitter is not measured network noise. Train a histogram classifier; report held-out classification accuracy and plug-in empirical mutual information on test tuples (finite-sample bias possible).

| Mode | Accuracy 1 | Accuracy 4 | Accuracy 16 | Test plug-in MI at 16 | Mean bytes at 16 |
|---|---:|---:|---:|---:|---:|
| Distinguishable noisy | 100% | 100% | 100% | 2.000 bits | 5120 |
| Padded status/size, timing remains | 49.000% | 69.275% | 86.325% | 1.641119 bits | 8192 |
| Uniform envelope, class-dependent stop | 24.725% | 24.225% | 100% | 2.000 bits | 5120 |
| Fixed public horizon | 24.725% | 24.225% | 24.425% | 0.003317 bits | 8192 |

20 assertions passed in isolated JavaScript, including admission cap, duplicate admission, release, double release and recovery. Synthetic admission reserves 8192 bytes per session, eight simultaneous sessions, 65536 total reserved bytes. This is not actual network resource enforcement. Reproduce: node research/vorticavium/horizon_observation_experiment.mjs ; private implementation commit 9d193133d55fe93604c5462710b370858669e636.

## Interpretation

Repeated noisy observations recover timing distinctions. Early stopping reveals state even with equal-sized envelopes. A class-independent fixed horizon yields chance-level classification in the constructed model; not proof of real traffic indistinguishability. It costs 60% more mean bytes than the early-stop comparison, not including headers or actual protocol overhead. User accepts increased bandwidth for occasional history transfer, subject to aggregate admission and resource limits. Do not credit wormhole acceleration with this advantage: fixed-rate can employ identical envelope controls.

Next: real isolated endpoint timing and encrypted framing, direction/count/retry leakage, adversarial congestion, disconnects, secure retirement and persistent transactional replay, concurrent admission, workload and latency measurement. Test against fixed rate with identical controls. No production changes, no live data or deployment. V1 remains online-only with evenly spaced fixed-rate refresh resources; horizon research is not deployed NODSEL source.
