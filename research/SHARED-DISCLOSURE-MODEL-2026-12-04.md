# Shared dependency disclosure model — 2026-12-04

**RESEARCH ONLY — NOT DEPLOYED.** For verified deployed encryption see [NODSEL](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic). This is a simple probability fixture, not a KEM combiner proof, novel primitive, cryptanalysis, or production security measurement.

## Motivation and attribution
Alotaibi, Fetais and Al-Kuwari (2026) analyze common-cause exposure in PQC/QKD hybrid systems. Their common-cause observation motivates the following independently written educational enumeration, not a replication of their full theorem. NULLADIT does not assume QKD or assign measured probabilities to endpoint compromise. NIST FIPS 203, 204 and 205 define distinct primitives; their conformance does not establish independence of implementation failures.

## Model and experiment
Let C be a shared disclosure event with probability s; A and B independent component-specific disclosure events with probabilities p and q, also independent of C. Observed disclosures are X=C or A and Y=C or B. In this idealized model P(X)=s+(1-s)p, P(Y)=s+(1-s)q, and P(X and Y)=s+(1-s)pq. Derivation: condition on C, which discloses both when true. The joint event cannot be less likely than s. These are hypothetical probabilities, not cryptographic security-bit estimates.

The standard-library unittest file tests the formula over 729 parameter triples with 512 latent states per triple, plus edge cases and a counterexample to multiplying marginal probabilities. Local execution of the exact file: 3/3 tests passed (0.048s); Git blob ce8e5dfd318ac77dad9875d573ed8e293d847f78. No real keys, accounts, network observations, or personal data. CI and independent review outstanding.

For s=p=q=0.1, each marginal is 0.19, joint is 0.109 rather than 0.0361. No assumption of empirical failure probability is warranted. A shared endpoint or recovery dependency can defeat both layers; distinct cryptographic assumptions alone do not prove independent implementation exposure. An ordinary wallet forgery, compromised messaging verifier/recovery, and compromised settlement must be separate threat classes. A future defensive assertion should demonstrate that chain authorization alone cannot replace an established off-chain messaging identity, while recognizing that a compromised endpoint may expose both secrets. No new Solidity requirement demonstrated. VESTIGIUM independent verification, threat model and governance gates remain prerequisites; no production prototyping or activation here. No collection or retention change.

## References
- Mona Alotaibi, Noora Fetais, Saif Al-Kuwari. *Correlated Failures in Hybrid Post-Quantum and Quantum Key Distribution: A Formal Security Model*. arXiv preprint, November 29, 2026. https://arxiv.org/abs/2611.39984
- National Institute of Standards and Technology. *Module-Lattice-Based Key-Encapsulation Mechanism Standard*. FIPS 203, August 13, 2024. https://doi.org/10.6028/NIST.FIPS.203
- National Institute of Standards and Technology. *Module-Lattice-Based Digital Signature Standard*. FIPS 204, August 13, 2024. https://doi.org/10.6028/NIST.FIPS.204
- National Institute of Standards and Technology. *Stateless Hash-Based Digital Signature Standard*. FIPS 205, August 13, 2024. https://doi.org/10.6028/NIST.FIPS.205
