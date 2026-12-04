# Exact Transit theory

**Research only. No production deployment is claimed.** Exact Transit was developed by **NULLADIT**, an Apesoft Canada project. [NODSEL](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic) records verified deployed encryption.

## What it does

Exact Transit is a receiver-side rule for encrypted device-to-device history transfer. A valid encrypted session tells the recipient that a message came through the authenticated channel. Exact Transit asks a separate question. Did both devices approve these exact history bytes, in this exact order, for this transfer?

Before import, the source describes the selected archive in a manifest. A manifest commits to the ordered segments, their lengths and digests, and the archive boundary. Both enrolled devices authorize the same commitment, which is bound to the transfer and its authenticated session. After decryption, the destination checks each segment against its approved position and checks that the complete archive matches the authorized boundary. It commits the archive only after all required checks pass. A failed or interrupted transfer before commit leaves no partially imported history.

For example, suppose both devices authorize segments A, B and C in that order. If the authenticated source sends A, C and B, all three segments might decrypt successfully. The destination still rejects the import. The same rule rejects replacing B, truncating C or appending D.

## What the theory claims

Under the assumptions that the endpoint keys remain trusted, the approvals and commitment are sound, and the receiver enforces freshness, ordering and atomic storage, a successful import should equal the archive authorized by both devices for that transfer. The claim concerns the accepted payload. It does not establish that the archive is a complete record of everything that ever happened, or protect a compromised endpoint that approves or imports arbitrary data.

Authentication, transport concealment and import authorization must each be evaluated. Ratcheting protects the cryptographic session. Exact Transit binds what the receiver may import. A separate transport experiment can use fixed-size traffic and cover scheduling to reduce visible differences. Exact Transit alone makes no claim about hiding communication timing, volume or endpoints.

## Evidence and research scope

NULLADIT has tested a private Aurora Passage candidate with disposable histories. Isolated checks exercised substitution, truncation, omission, reordering, duplication and unexpected extra data. These are engineering results for a candidate, with independent review and production verification still pending.

A useful public experiment holds the approved manifest constant and varies one condition at a time using synthetic records. For each run, record whether the receiver accepted, whether it persisted anything, and whether the persisted archive equals the approved bytes. Traffic analysis requires separate measurements of request timing, size and endpoints under a stated observer model. Use synthetic identities and generated histories. Keep raw user data, real message content and device secrets outside research fixtures.

**Aurora Passage · CA: no separate address verified** is the software release. **Aurora Covenant · CA 0x738Ebf0d99D2a0c92d7A667b825ae8aa771E9e4e** is the release registry on ZKsync Era mainnet, chain ID 324. Exact Transit authorization and import checks occur at the endpoints during the software transfer.
