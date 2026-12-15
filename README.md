# [Open Nulladit.org ↗](https://nulladit.org/)

## PELAVIUM

**pel-AY-vium · Experimental cryptographic privacy research**

**RESEARCH ONLY — NOT DEPLOYED.** For the designated production encryption reference, see [NODSEL](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic).

> [!WARNING]
> **[nulladit.org](https://nulladit.org/) is the only domain Apesoft Canada will ever use to offer NULLADIT, including enterprise access.** Treat any other domain claiming to offer NULLADIT on our behalf as malicious. See our [official domain notice and guidance on impersonation](https://github.com/apesoft-official/nulladit-opensource-messenger-client/blob/main/README.md#official-nulladit-domain).

## Message encryption and traffic privacy

Apesoft Canada’s [SFO3 production gateway](https://node.nulladit.org/ratchet/v3/config) reported Aurora Passage with X25519 and ML-KEM-768 on December 15, 2026. The standard public browser client uses Classical v1. See [NULLADIT encryption and message labels](https://nulladit.org/encryption/) for what a gateway report can establish. The research status on this page applies to PELAVIUM and its traffic privacy experiments.

Encryption protects message contents, but communication patterns can reveal relationships. PELAVIUM investigates whether encrypted relationship envelopes, pooled traffic and synthetic cover traffic can reduce the information available to observers. Its conceptual inspiration includes cryptocurrency privacy pools and the phenomenon of snow blindness: meaningful signals become harder to distinguish amid abundant unrelated activity. This is a metaphor, not a security proof.

## Snowblindness: pooled envelopes and cover traffic

[Snowblindness](SNOWBLINDNESS.md) is a PELAVIUM research concept for mixing real encrypted messages with node- and wallet-generated decoy envelopes to reduce traffic-analysis confidence about human communication patterns. The envelope pool is deferred and not deployed; the concept is not an anonymity guarantee or a post-quantum deployment claim. The [PELAVIUM v1 shielded-pool model](PELAVIUM-V1-SHIELDED-POOL.md) now accumulates a pool-wide 25%-of-total cover budget, includes every covered account through opaque epoch tokens, assigns cover toward the least-observed accounts, and caps node rewards to authorized synthetic retrieval receipts. Coverage has a non-shrinking two-year minimum rolling period with budget-based extension. When an abandoned token finally expires, its private retirement commitment covers one real token and four synthetic identities; those retirement identities create no rewarded traffic. It is not integrated with a live client, gateway, node, NODSEL, reward contract or production release.

## Nulladit's 3Gold Pelavium Traffic Standard (N3GPTC)

[N3GPTC](research/N3GPTC/README.md) describes an experimental paired-pulse, rotating-team standard with alternating traversal directions. Its [open-source membership verifier](research/N3GPTC/verify_membership.py) checks the finite-set result for disjoint teams; it does not establish operational anonymity, post-quantum security or deployment readiness. The public research specification records the reported synthetic study and its limitations.

See the [3Gold requirements for encrypted messaging](N3GPTC.md) and the [second calculation of the published results](research/N3GPTC/verify_continuity.py). The calculation checks overlapping batches using just the number of visible operators in the previous triple.

## NULLADIT Quanographics

[NULLADIT Quanographics (Quanographic research)](research/QUANOGRAPHICS.md) is Apesoft Canada's quantum-inspired research programme into endpoint-private observations, shared randomness and the limits of a recorder's knowledge. It uses classical mathematical models and ordinary hardware; quantum or information-theoretic security and production deployment are not established. The [Vorticavium Contact Seal](research/VORTICAVIUM-CONTACT-SEAL.md) describes a separate research hypothesis. Official project: [NULLADIT](https://nulladit.org/). Public introduction: [Introducing NULLADIT Quanographics by Apesoft Canada](https://medium.com/@apesoftcanada/introducing-nulladit-quanographics-a5b12050a5ef).

## Research programme
- Hybrid elliptic-curve and lattice-based cryptography; explicit classical and quantum threat models.
- Encrypted relationship envelopes and recipient retrieval privacy.
- Traffic pools, synthetic traffic, bandwidth limits and economic sustainability.
- Formal models, proofs where established, reproducible experiments, benchmarks and adversarial simulations.
- Limitations including timing correlation, active adversaries, collusion, traffic scarcity and endpoint compromise.

## Canonical research candidate

The [Proposed Deployment Logic](PROPOSED-DEPLOYMENT.md) defines the public candidate lifecycle. The [candidate source](proposed_deployment.py) is currently a fail-closed scaffold, not a functional transport. See the [BSCA constitution](research/BSCA-CONSTITUTION.md), [ROT introduction](research/ROT/README.md), and [cryptographic compromise threat model](research/CRYPTOGRAPHIC-COMPROMISE.md). Automated tests are configured in the [research workflow](.github/workflows/proposed-deployment.yml); passing tests do not authorize deployment.

## Scientific discipline
Label hypotheses, formal proofs, simulations and empirical results separately. Publish assumptions, methods, synthetic datasets and negative results. A simulation is not a proof; a proof under a model is not a guarantee of operational anonymity. No production adoption is implied by publication.

## The Nonce Hypothesis

[The Nonce Hypothesis](research/NONCE-HYPOTHESIS.md) presents a causal scalar-field model of local event intensity, causal partial ordering, a screened point-source solution and a reproducible numerical consistency campaign. It is research only: the recorded simulations test the implementation of the stated equations, not whether nature uses the model.


All contributions follow the [engineering constitution](CONSTITUTION.md).

## Research agents and promotion boundary

Scheduled agents investigate post-quantum resistance while the project lead is at work: they review primary sources, formulate and test hypotheses in isolated reproducible experiments, and document limitations and negative results. The project lead decides what to implement after examining the evidence. Agent output is not proof, independent review, or release authority. PELAVIUM remains research-only unless a specific candidate passes review and the applicable approval process. Node updates remain voluntary, and users are intended to choose which nodes they trust. See [Research Agents, Scientific Review, and Optional Updates](RESEARCH-AND-OPTIONAL-UPDATES.md).

## The architecture of trust
Privacy is not a privilege conferred by an intermediary. NULLADIT seeks to make confidential communication an architectural property rather than a promise of institutional discretion. Independent operation, verifiable cryptography and interoperable clients are complementary goals, not substitutes for security review. No system is invulnerable; claims must follow evidence.

| Project | Responsibility |
| --- | --- |
| NULLADIT Core | Proprietary protocol and node operations; private repository |
| [NOMC](https://github.com/apesoft-official/nulladit-opensource-messenger-client) | Public messenger clients, device installers and independent web/app builds |
| [NODSEL](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic) | Public transparency for actual deployed encryption revisions |
| [PELAVIUM](https://github.com/apesoft-official/nulladit-pelavium) | Experimental privacy research, not deployed |


See [AURORA-COVENANT.md](AURORA-COVENANT.md) for the Aurora graph-root deployment report and the Aurora Covenant child verification status. On 28 November 2026, project CI reconciled the successful chain-324 receipt, root and all nineteen child addresses and observed nonempty code. Exact source-to-native-bytecode equivalence, configured roles, independent approval and production activation remain unverified.

Developed by **Apesoft Canada** · **Inviolable Conversations**

## Cryptography Evidence Lab

[Open tester source](tester/index.html) or download the standalone HTML and serve locally (HTTPS or localhost for Web Crypto). Evidence maturity rankings are not security scores. The local AES-GCM sanity checks do not test deployed NULLADIT; the NODSEL source-to-release mapping remains unverified. No wallet, personal data or smart contract required.


## Constitutional accountability

[VESTIGIUM](VESTIGIUM.md) is a proposed accountability protocol for privacy-preserving delivery evidence. Its research contract stores opaque batch commitments only; it does not reveal message contents or grant access to protected data. The November 27, 2026 Aurora graph receipt was reconciled by read-only project CI on November 28, including the Aurora Covenant and Vestigium child addresses and nonempty code. This single-provider evidence does not establish independent source-to-bytecode equivalence or active production authority.

## VESTIGIUM — Evidence without surveillance

Read the [Doctrine of Evidentiary Restraint](VESTIGIUM-PHILOSOPHY.md). **Prove the violation, not the conversation.** VESTIGIUM is a proposed accountability doctrine, not a deployed surveillance or access mechanism.

## NULL22 representation and node rewards

See the [NULL22 Representation and Node Service Compensation policy](TOKEN-REPRESENTATION-AND-NODE-REWARDS.md). It records Apesoft's representation limits and the proposed opt-in Proof-of-Service reward standard; it does not determine legal classification or replace applicable valuation and reporting rules.

## NSELCBA standalone deployment

The [Node Service Exchange Lawful Canadian Barter Attestation (NSELCBA)](research/NSELCBA.sol) was deployed as a standalone contract on ZKsync Era (chain 324) on November 28, 2026 at `0x345b71De17C351fdc8AC964d5ADF67Fe36bCd627`. Project read-only CI reconciled the reported successful receipt and matching deployed runtime native hash at block 73141656. This is project-generated evidence, not independent certification. Independent technical review, constitutional approval, legal review, source-to-artifact provenance, and integration with the Proof-of-Service reward gate remain outstanding. The contract is not represented as production-integrated or activated. Its title is not a legal finding; it does not determine securities or tax classification, verify service performance, or prove token delivery. See the [canonical operator terms](docs/NSELCBA-OPERATOR-TERMS.md), [compatibility review](docs/NSELCBA-COMPATIBILITY-REVIEW.md), and [compiled EraVM artifact](research/artifacts/NSELCBA-era-0.8.24-zksolc-1.5.15.json). Compilation and tests are not deployment approval.

See [the consolidated deployment and whitepaper bulletin](WHITEPAPER-DEPLOYMENT-UPDATE-2026-11-28.md) for the receipt and evidence limitations. Do not redeploy the existing contract. No mining or production activation is implied.

## Historical hybrid messaging test (November 29, 2026)

A separate isolated NULLADIT hybrid messaging fixture passed. It did not test the PELAVIUM traffic pool, which remains deferred and research-only. See the [integration update](HYBRID-MESSAGING-INTEGRATION-UPDATE-2026-11-29.md).

## Security and assurance

See [NULLADIT assurance and security readiness](ASSURANCE.md) for the review framework, release requirements and current limits of assurance. Readiness is not independent certification or attestation.
