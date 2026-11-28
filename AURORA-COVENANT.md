# AURORA COVENANT — deployment status

**STATUS: PROJECT CI REPORTS RECEIPT AND ALL 19 CHILD ADDRESSES RECONCILED; SOURCE-TO-BYTECODE IDENTITY AND PRODUCTION ACTIVATION NOT VERIFIED.**

On 27 November 2026, an operator-supplied ZKsync Era (chain 324) receipt reported a successful deployment of the atomic graph root, **NVSPAtomicFoundingDeployment**, at `0x3f9b8a59d9ab9841e5aa6244e1fc4bd6404789b5`, in block `73129641`. The reported transaction is [0x813c74d4058a8bd58b39472d0a088e3262aae7ed97c191f2cbb655447507b2d6](https://explorer.zksync.io/tx/0x813c74d4058a8bd58b39472d0a088e3262aae7ed97c191f2cbb655447507b2d6).

The deployment bulletin lists `AuroraCovenant` at `0x738Ebf0d99D2a0c92d7A667b825ae8aa771E9e4e`, but classifies the child addresses as rehearsal-derived pending independent reconciliation. The reported root transaction therefore supports saying that the Aurora graph root was deployed; it does not, by itself, verify this child address, its runtime bytecode against the source, or that release-record functions are active. See the [deployment bulletin](docs/AURORA-DEPLOYMENT-2026-11-27.md) and [consolidated deployment update](WHITEPAPER-DEPLOYMENT-UPDATE-2026-11-28.md).

Aurora Covenant is designed as a governance-gated release registry beneath the original eight NULLADIT contracts. It records an exact source revision, artifact digest and manifest digest only when the designated three-constituency election approves the matching action and its delay has elapsed. It does not alter the founding contracts, execute upgrades, install software, force nodes to update, or establish that a release is safe. Deployment of a graph root does not itself establish constitutional approval, production activation, or security certification.

## Verification and adoption status

Before treating the Aurora Covenant child as a verified production contract, independently reproduce the pinned source/artifact and match its native hash and runtime code to the mainnet transaction, verify the eight founding addresses and interfaces, authenticate the election snapshot provider, and complete appropriate review and tests. Repository publication and a successful root receipt are not a governance vote. Any production promotion remains subject to NULLADIT's applicable constitutional process and separate approval. NODSEL documents actual deployed encryption source and provenance.

A runtime code hash pins only a proxy shell if a founding address is a proxy. Identify and verify implementation, beacon, and administrative paths before relying on the commitment.

## Vestigium accountability companion

Vestigium at `0x49a6de9673b52499fff9466731e1bf77df58ce1f` was likewise reconciled to receipt events and nonempty code; artifact identity and configured roles remain unverified. It must not be described as active or production-integrated on this evidence alone. The companion is intended to record opaque batch roots only; it does not establish individual misconduct or grant access to protected data. See [VESTIGIUM.md](VESTIGIUM.md).

## 28 November 2026 — subsequent evidence reconciliation

PELAVIUM's [pinned Aurora status](https://github.com/apesoft-official/nulladit-pelavium/blob/64e5c467ed5d3338015b27143178573bab3e277e/AURORA-COVENANT.md) reports receipt reconciliation of the root and all 19 child addresses; its [pinned Vestigium record](https://github.com/apesoft-official/nulladit-pelavium/blob/64e5c467ed5d3338015b27143178573bab3e277e/VESTIGIUM.md) specifically reports chain-324 CI observations of nonempty code at blocks 73129641 and 73140441. This supersedes older *rehearsal-only address* wording as the current project-reported evidence, not as a new independent chain verification by this repository. The underlying RPC responses and source-to-native-bytecode match still require independent review; configured roles, constitutional approval, production integration and activation are not established. No endpoint, privilege, mining or cryptographic release change is authorized. The original deployment bulletin remains a historical record.

### 28 November 2026 — native artifact hash comparison (21:00 UTC)

The [pinned PELAVIUM constitutional evidence update](https://github.com/apesoft-official/nulladit-pelavium/blob/2c5136537f75dcfc6709039cc4d95621929ab3c9/CONSTITUTION.md) reports that project CI matched 20/20 current compiled native artifact hashes to the previously recorded deployment-event hashes (root plus nineteen children). This updates the project-reported evidence beyond address and code-presence reconciliation. The underlying job output and independent RPC receipt were not independently reproduced in this review. It does not establish original build provenance, deployed runtime state, configured roles, independent security review, constitutional approval, production integration or activation; all such gates remain unchanged. No contract or endpoint is changed by this note.
