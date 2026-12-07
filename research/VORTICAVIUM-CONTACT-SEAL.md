# NULLADIT Vorticavium Contact Seal

**RESEARCH ONLY — NOT DEPLOYED.** Developed by **NULLADIT (Apesoft Canada)** as part of [Quanographics](https://github.com/apesoft-official/nulladit-pelavium/blob/c6e870ba29ba7d8a4f738759fc2bd840243c540f/research/QUANOGRAPHICS.md). See [NODSEL](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic) for NULLADIT’s deployed-encryption reference.

## The hypothesis

Suppose an observer records both the contact and messaging relays and later obtains the historical transport keys. Can the archive alone reconstruct the contact key? Contact Seal tests the hypothesis that the archive is insufficient when the devices also derive the key from an independent, high-entropy secret that the observer never obtains.

Quantum entanglement inspired the question of what two parties can share that a recorder cannot observe. Contact Seal uses ordinary devices and classical cryptography. In this model, users share the independent secret through a separate private channel. A different channel only helps if the secret stays beyond the same observer’s reach, including after later access to channel logs or backups. A short or predictable code may be guessable. Backups, endpoint compromise and plaintext exposure are separate ways the privacy assumption can fail.

## The working model

1. Both people verify each other’s device identity and approve the pairing.
2. A dedicated contact service delivers a sealed, one-use QR envelope after both approvals.
3. The devices combine the authenticated QR seed with the independent private secret and confirm possession of the same derived key. The secret stays outside both relays.

## Evidence

Two synthetic Chromium sessions took turns online and confirmed the same key through a separate local HTTPS contact relay. Captured relay requests contained no copy of the private secret. The sessions retained their device state in memory. See the [pinned public browser trial and reproduction notes](https://github.com/apesoft-official/nulladit-opensource-messenger-client/blob/da7b88a593849f02925ab7b620116ecf57364f50/docs/CONTACT-SEAL-BROWSER-TRIAL.md).

The trial used classical WebCrypto and exercised pairing and key confirmation. Production pairing and ordinary message delivery using the confirmed key remain unverified. Post-quantum security and information-theoretic secrecy remain unproven.

## How to test the claim

Give an evaluator both relay archives, the public protocol and the historical transport keys from a synthetic pairing. Withhold the independent secret and check whether the evaluator can recover the confirmed contact key or verify guesses for the secret offline. Repeat with the secret supplied as a positive control. Recovery from the archive alone falsifies the hypothesis for that test. Failure to recover the key in a trial supplies evidence about that fixture and threat model. A stronger claim needs an analysis of the uncertainty that remains after everything available to the observer is disclosed.
