# AURORA COVENANT — deployment status

**STATUS: AURORA GRAPH ROOT DEPLOYMENT REPORTED; THE AURORA COVENANT CHILD INSTANCE IS NOT INDEPENDENTLY VERIFIED.**

On 27 November 2026, an operator-supplied ZKsync Era (chain 324) receipt reported a successful deployment of the atomic graph root, **NVSPAtomicFoundingDeployment**, at `0x3f9b8a59d9ab9841e5aa6244e1fc4bd6404789b5`, in block `73129641`. The reported transaction is [0x813c74d4058a8bd58b39472d0a088e3262aae7ed97c191f2cbb655447507b2d6](https://explorer.zksync.io/tx/0x813c74d4058a8bd58b39472d0a088e3262aae7ed97c191f2cbb655447507b2d6).

The deployment bulletin lists `AuroraCovenant` at `0x738Ebf0d99D2a0c92d7A667b825ae8aa771E9e4e`, but classifies the child addresses as rehearsal-derived pending independent reconciliation. The reported root transaction therefore supports saying that the Aurora graph root was deployed; it does not, by itself, verify this child address, its runtime bytecode against the source, or that release-record functions are active. See the [deployment bulletin](docs/AURORA-DEPLOYMENT-2026-11-27.md) and [consolidated deployment update](WHITEPAPER-DEPLOYMENT-UPDATE-2026-11-28.md).

Aurora Covenant is designed as a governance-gated release registry beneath the original eight NULLADIT contracts. It records an exact source revision, artifact digest and manifest digest only when the designated three-constituency election approves the matching action and its delay has elapsed. It does not alter the founding contracts, execute upgrades, install software, force nodes to update, or establish that a release is safe. Deployment of a graph root does not itself establish constitutional approval, production activation, or security certification.

## Verification and adoption status

Before treating the Aurora Covenant child as a verified production contract, independently reconcile its address and runtime bytecode with the mainnet transaction and pinned source/artifact, verify the eight founding addresses and interfaces, authenticate the election snapshot provider, and complete appropriate review and tests. Repository publication and a successful root receipt are not a governance vote. Any production promotion remains subject to NULLADIT's applicable constitutional process and separate approval. NODSEL documents actual deployed encryption source and provenance.

A runtime code hash pins only a proxy shell if a founding address is a proxy. Identify and verify implementation, beacon, and administrative paths before relying on the commitment.

## Vestigium accountability companion

Vestigium is listed as a child in the same reported graph, but its child address and bytecode also remain unreconciled. It must not be described as active or production-integrated on this evidence alone. The companion is intended to record opaque batch roots only; it does not establish individual misconduct or grant access to protected data. See [VESTIGIUM.md](VESTIGIUM.md).
