# INVICTAVIUM Step 1 — EVM signature-compromise and contract-necessity review

**Status: research only. Not a Solidity release, legal opinion, governance approval, or deployment authorization.**  
**Date:** 30 November 2026

## Question

Can an additional NULLADIT layer preserve a user's messaging identity if a future quantum computer can forge the user's ordinary EVM wallet signature?

The answer depends on what is compromised:

1. **Wallet authentication is compromised:** an attacker may be able to impersonate an EVM account wherever the application trusts that wallet signature.
2. **The chain's consensus, settlement proof, bridge, or contract execution is compromised:** an application contract cannot make the chain's state trustworthy by itself.

A smart account with independent post-quantum signature validation could address the first case for transactions executed through that smart account. It cannot solve the second case, and it cannot protect an application that continues to accept the vulnerable EOA signature as authority.

## Algorithm roles

- **ML-KEM (FIPS 203)** is a key-encapsulation mechanism for establishing shared secrets. It is not a digital signature and does not prove who sent a message.
- **ML-DSA (FIPS 204)** is a digital-signature algorithm. It can authenticate a signed operation only when the verifier, key lifecycle, domain binding, and recovery path are correctly implemented.
- **SLH-DSA (FIPS 205)** is a separate hash-based signature standard that may be evaluated as cryptographic diversity. Its costs and suitability for on-chain verification have not been measured here.

NIST publishes FIPS 203, 204 and 205 as standards, with errata or planning notes on the publication pages. Implementations must track the current standard text and errata. Use of a standardized primitive does not certify a complete protocol or NULLADIT implementation.

## Recommended separation

### Messaging identity

Generate endpoint messaging keys independently from wallet keys. Wallet proof may open a short-lived application session; it must not derive, recover, replace, decrypt, or authorize access to messaging secrets. Contact identity changes require explicit verification and an authenticated recovery process. A compromised wallet must not silently replace a pinned endpoint key.

This separation can protect message confidentiality and endpoint authentication without making message security depend on an EVM contract. It is the first research path because it fits the constitutional default of zero new contracts.

### On-chain account authority

If the product also needs the user's **on-chain assets or contract actions** to remain safe after ECDSA wallet compromise, evaluate a custom ZKsync smart account whose transaction-validation path checks an independent post-quantum signature. ZKsync documents native account abstraction and custom signature schemes. This is a separate capability from messenger encryption.

A viable account prototype must bind each signature to the chain ID, account address, operation hash, nonce, validity window, and key epoch. Rotation and recovery must not contain an ECDSA-only administrator escape hatch. A verifier interface or mock verifier is not evidence of ML-DSA security. No gas, bytecode-size, denial-of-service, deployment, recovery, or compatibility measurements have been performed for a real verifier.

## Contract-necessity decision

**No new messaging, key-registry, or Vestigium contract is justified by this review.** Independent endpoint keys, contact pinning, recovery, and transparency can first be developed and tested off chain. Writing a wallet-to-key hash on chain does not help if the same vulnerable wallet signature can replace that hash.

A research-only smart-account prototype may be considered specifically for on-chain transaction authority. Before writing a production-capable Solidity package, the project must show:

- A real user requirement that cannot be met with independent off-chain messaging keys or existing approved contracts.
- A standards-conformant, independently reviewed verifier or proof system, including performance and adversarial-input limits.
- A recovery and rotation model that remains safe when the original wallet key is fully compromised.
- ZKsync account-validation and fallback-path tests proving that every transaction path enforces the new authorization.
- Independent security review, applicable panel approval, and the required exact-source, artifact, manifest, and signer verification.

The project's research charter makes zero new contracts the default and requires verified VESTIGIUM deployment, independent review, and applicable constitutional governance approval before production integration. The checked-in `Vestigium.sol` is labelled research only. Public PELAVIUM documentation reports that project CI reconciled the VESTIGIUM child address to chain-324 receipt events and observed nonempty code at deployment block 73129641 and snapshot block 73140441. However, the private deployment manifest still labels the root receipt and child address unverified. That repository-level discrepancy needs reconciliation against the raw receipt/logs and current chain state. Even the public CI report does not verify runtime bytecode against the pinned source/artifact, configured roles, independent review, or production activation. **The VESTIGIUM production prerequisite therefore remains unmet; do not deploy or request an owner signature for a new contract now.**

## Legal and constitutional logic

INVICTAVIUM can become a NULLADIT constitutional policy and a technical release requirement. Code or a repository document does not enact Canadian legislation, create a regulatory exemption, or override a lawful order. Any public terms or legal instrument needs qualified Canadian counsel to assess the actual entity, service, data flows, consent, retention, and cross-border roles.

The public design should state that wallet authentication proves control of a cryptographic account only; it does not grant consent to inspect messages or confer authority over a user's endpoint keys. Do not add message-content monitoring, raw personal data, identities, contact relationships, or private keys to a registry. Minimize any wallet, nonce, account, and audit metadata to a documented purpose and retention period.

The legal review must distinguish privacy safeguards from interception and production obligations. PIPEDA and British Columbia's PIPA contain purpose, collection, safeguard, and retention requirements within their respective scopes. Criminal Code s. 184 addresses interception of private communications and contains limited exceptions; it is not a blanket product authorization. Obtain counsel's review before any content-capture, evidence-retention, or disclosure workflow.

## Research-only acceptance plan

Use isolated synthetic accounts and a test chain. Record the exact code revision and verifier build. Test at minimum:

1. Demonstrate that possession of a simulated EVM private key alone cannot create, rotate, or recover the independent messaging identity.
2. Reject wrong-key, malformed, expired, cross-chain, wrong-account, wrong-operation, duplicate-nonce, stale-epoch, and replayed signatures.
3. Exercise key rotation and recovery after full compromise of the old wallet key; reject attempts to use the ECDSA path as an undisclosed bypass.
4. Attempt every ZKsync transaction path, including deployment, account validation, paymaster, recovery, and fallback or priority mode.
5. Measure ML-DSA (and any alternative) verification cost, calldata size, deployment size, and worst-case invalid-input cost on the target network.
6. Separately test messenger encryption against gateway/node plaintext exposure. A smart-account test is not a messaging-confidentiality test.

No acceptance result in this document has been run. Passing these tests would still require independent review and governance approval; it would not demonstrate protection against a compromised chain or an absolute quantum-proof system.

## Primary references

- NIST, [FIPS 203 — ML-KEM](https://csrc.nist.gov/pubs/fips/203/final)
- NIST, [FIPS 204 — ML-DSA](https://csrc.nist.gov/pubs/fips/204/final)
- NIST, [FIPS 205 — SLH-DSA](https://csrc.nist.gov/pubs/fips/205/final)
- ZKsync, [Account abstraction](https://docs.zksync.io/zksync-protocol/era-vm/account-abstraction)
- ZKsync, [Building smart accounts](https://docs.zksync.io/zksync-protocol/era-vm/account-abstraction/building-smart-accounts)
- Ethereum Improvement Proposals, [EIP-4337](https://eips.ethereum.org/EIPS/eip-4337) — relevant to compatible deployments; not a substitute for ZKsync's native account-abstraction rules.
- Canada, [PIPEDA full text](https://laws-lois.justice.gc.ca/eng/acts/p-8.6/FullText.html)
- British Columbia, [Personal Information Protection Act](https://www.bclaws.gov.bc.ca/civix/document/id/complete/statreg/00_03063_01)
- Canada, [Criminal Code s. 184](https://laws.justice.gc.ca/eng/acts/c-46/section-184.html)

This is an engineering research note, not legal advice or an independent cryptographic audit.
