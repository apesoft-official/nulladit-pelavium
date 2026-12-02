# VORTICAVIUM: Cryptographic Event Horizon Hypothesis — Experiment 004
December 1, 2026 Pacific. Experimental research only.

## Theory
The founder proposes a black-hole-inspired boundary: as a temporary authenticated wormhole evolves, retired states and consumed permissions become inaccessible, and unauthorized observations reveal as little useful information as possible. Physical light confinement is a metaphor, not a security theorem. An observer cannot be forced to forget captured information. One-way key evolution with erasure, independent fresh-secret recovery, irreversible authorization consumption and traffic-analysis resistance are separate requirements.

## Executed experiment
Four equally likely synthetic internal states (unknown, active, consumed, expired), 1000 observations each. Compare distinguishable status/size/timing, uniform status/size with distinguishable timing, and uniform status/size/timing. The classifier selects the most frequent class for each exact observed tuple. Empirical mutual information is calculated on those tuples.

| Model | Classification accuracy | Mutual information (bits) | Mean bytes | Mean simulated ticks |
|---|---:|---:|---:|---:|
| Distinguishable baseline | 100% | 2 | 176 | 2.5 |
| Uniform status and size only | 100% | 2 | 512 | 2.5 |
| Uniform status, size and timing | 25% | 0 | 512 | 4 |

17 assertions passed in isolated JavaScript, including synthetic independent approval, wrong destination, unauthenticated use, consumption, replay, snapshot/reload, reopening, expiry and clock rollback. The ledger is a model, not authenticated cryptography or transactional durable storage. Exact private implementation commit e7414cf96b8dcfe1e910c1e53a4c49877e283ed7; reproduce in private research checkout: node research/vorticavium/event_horizon_experiment.mjs.

## Limitations and next experiment
Zero leakage is by construction for the modeled tuple only. Padding costs 2.91x mean response bytes and timing equalization costs 1.6x mean delay in this model. No real network, measured latency, actual cryptography, or side-channel resistance tested. Packet count, direction, retries, jitter, malicious relay observations and compromised endpoints remain open. Legitimate outcomes require authenticated protected responses; uniform external envelopes must never falsely authorize requests. Compare fixed-rate with identical retirement and padding controls. Next: isolated endpoint timing measurements, held-out classifiers, actual cryptographic key retirement, transactional tombstones, concurrency and resource bounds. References: Signal Double Ratchet specification https://signal.org/docs/specifications/doubleratchet/ ; TLS record padding and traffic analysis RFC 8446 section 5.4 https://www.rfc-editor.org/rfc/rfc8446.html . No novelty claimed.

V1 remains online-only and evenly spaced fixed-rate. No experimental horizon, randomized budget or compression is promoted to deployed NODSEL. No production changes authorized.
