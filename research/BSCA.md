# Bidirectional Stochastic Cover Activity (BSCA)

RESEARCH ONLY — NOT DEPLOYED.

Research hypothesis: synthetic submission and synthetic discovery may reduce the information disclosed by observable communication events. A running client, not a wallet itself, performs network activity. Offline devices cannot independently participate.


## 50/50 synthetic amount randomization (research requirement)

For every **synthetic** transit event, the offline model applies an independent fair-coin decision with probability 1/2 of replacing its abstract amount with a random value from a configured valid amount domain. Apply the same rule separately to outgoing submissions and incoming discoveries. The decision is sampled per event; it is not a guarantee that exactly half of any finite batch will be randomized. The model's `amount_randomized` field is experiment-only instrumentation and must never be transmitted.

This is not a claim that half of all network traffic is synthetic, and it does not randomize genuine message payload length. The current Python code is an offline accounting experiment using a seeded pseudorandom generator, not a production source of randomness, transport implementation, or wire-format change. A real transport would require separate protocol design, cryptographic randomness, privacy review, independent review, and deployment authorization.

A fair 50/50 switch alone cannot establish that observers cannot infer meaning. If randomized values have a different distribution from genuine visible amounts, or if timing, direction, size, retrieval, or event counts differ, an observer may still classify traffic. Evaluate amount-only inference and combined metadata inference against the prior-only baseline, report uncertainty and resource costs, and publish negative results. The hypothesis is reduced confidence under a stated model, not guaranteed indistinguishability.

## Evaluation requirements
Measure submission and discovery leakage separately and jointly. Compare against a prior-only classifier, accounting for class imbalance. Report uncertainty intervals, assumptions, bandwidth, storage, battery and latency costs. Include negative results and offline participation limitations. A chance-level result in a simulation is not a proof of indistinguishability against real adversaries.

## Scope
Use synthetic datasets and isolated experiments only. No live wallet integration, production network traffic, mining rewards, or deployment. Do not claim statistical impossibility without a formal model and proof. Production encryption remains separately documented in NODSEL.

## Initial executable research
The accompanying offline accounting model measures hypothetical traffic costs and prior-only classification baselines. It does not implement a network protocol or establish privacy properties.
