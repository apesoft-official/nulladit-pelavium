# NULLADIT Hybrid Messaging Integration Update - 2026-11-29

> **Historical record.** This report describes the November 29, 2026 test. See [NULLADIT encryption today](https://nulladit.org/encryption/) for the December SFO3 production profile and the separate status of the standard browser client.

## Separate integration milestone

A bidirectional hybrid-encrypted message exchange between two temporary wallets passed in an isolated research fixture. The test used elliptic-curve and lattice-based hybrid encryption and exercised recipient-side decryption, dual-signature authentication, unauthorized-wallet rejection, replay rejection, tampered-signature rejection, and one-time prekey consumption. It completed in 0.347 seconds with zero errors.

The fixture ran from the Frankfurt host checkout in a Docker container configured with `--network none`. Its recorded result identifies it as a research fixture. The node health response reported `experimental-local-preview` and `decentralized_network_live: false`.

## PELAVIUM boundary

This test did **not** exercise the PELAVIUM message pool, relationship envelopes, traffic pooling, or synthetic cover traffic. The PELAVIUM pool remains deferred and this repository remains research-only; no production adoption is implied.

The test commit is in the private Core repository: `df95a42f59fc5c08ca0fba899614d84d6797e9b8`. The official browser messenger integration remains pending. The next objective is to integrate the tested hybrid functionality into that browser client, while keeping PELAVIUM pool work separate.
