# VESTIGIUM | Who can see a NULLADIT traffic pool?

December 17, 2026 · Apesoft Canada · [VESTIGIUM specification](../../../VESTIGIUM.md)

**RESEARCH ONLY — NOT DEPLOYED.** The experiments below ran offline on invented data. [NODSEL](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic) is the project's deployed-source reference.

> **Do not attempt to inspect other people's traffic.** Under the [proposed policy](../../../CONSTITUTION.md), an unregistered visitor has no authority to browse a pool. Registering an account or controlling a wallet does not grant that authority. A recipient may retrieve only what their authorization covers. A verified node may perform only its assigned work.

A signed request outside those limits can supply evidence for independent review under the experimental design. A denial alone establishes no misconduct. A passive observer who sends nothing gives this model no request to verify. This research makes no claim that NULLADIT tracks, identifies or automatically penalizes observers.

## What a denied request reveals

We changed the contents of a four-slot synthetic pool in all 16 possible ways. The model returned identical denial bytes without reading any slot in **7,648 denied cases**. It also returned the correct assigned bit in all **32 permitted cases**. This positive control rules out a model that simply refuses everything.

| Question | Result in the model |
| --- | ---: |
| Could an unregistered visitor read a slot? | 0 of 1,920 cases |
| Could an ordinary account with no further grant read a slot? | 0 of 1,920 cases |
| Could any role list or count the pool? | 0 of 3,072 cases |
| Did changing unrelated slots alter any denied reply? | 0 of 57,360 pairs |
| Did changing unrelated slots alter a permitted reply? | 0 of 112 pairs |

These rows overlap. The full matrix has 4 roles × 6 proof states × 5 operations × 4 target slots × 16 pools = 7,680 cases. Each of 478 denied request configurations contributes 120 distinct pairs of pools. Each of two permitted configurations contributes 56 pairs that agree on the assigned bit.

**Why compare bytes?** As a control, we varied one bit in an otherwise fixed-length reply. Length checks missed the difference. Byte comparisons distinguished 64 of 120 pairs. The real-world timing, headers, caches, packet sizes and traffic patterns of a service remain untested. The model takes roles and proof states as trusted inputs.

## How many events do four receipts prove?

**One signed request produced four different commitments** when four isolated stores processed it with different random openings. All four referred to the same underlying challenge. The same store rejected a repeat even after closing and reopening the database. Two independent stores could each accept the same submission.

Count receipts separately from events. A repeated submission could be an ordinary retry. Matching challenge identifiers alone cannot show that the signed contents are identical. Keep comparison data private because it can link records. Independent review needs the underlying signed material and context. A stored digest alone cannot reconstruct it.

The separate signature experiment used temporary Ed25519 keys for a requester and a publisher. It rejected missing or unrecognized proofs, altered request labels, invalid openings, the wrong publisher and out-of-scope contexts. It assumes a trusted roster and a fixed test epoch. It does not verify a real denial, establish independent witnesses, attribute a human identity or provide post-quantum assurance. Neither experiment used actual messages, wallets, IP addresses, network traffic or production keys. No public ledger received evidence.

## Reproduce the results

Run from this revision's repository root. The [access model](../../../tests/test_vestigium_pool_scope.py) needs only Python. The [signature experiment](signed_review.py) also requires the Python cryptography package. We used Python 3.12.16, cryptography 50.0.0 and SQLite 3.55.0 on Linux.

```sh
python3 -I -B tests/test_vestigium_pool_scope.py
python3 -I -B research/vestigium/2026-12-17/signed_review.py
```

Local results were 4/4 access tests and 8/8 signature tests. The repository's Python discovery suite passed 23/23 including the four access tests. The signature tests run separately. These are finite checks. Independent review and any approval for deployment remain outstanding.

## Research basis

- [Earlier VESTIGIUM checkpoint study](https://github.com/apesoft-official/nulladit-pelavium/blob/b7146974b4b29117350eb910761fff89b844f999/research/invictavium/2026-12-03/0200.md) examined the importance of retained state. This run compares the effects of retaining and separating that state.
- [RFC 9421 §7.2](https://www.rfc-editor.org/rfc/rfc9421.html#section-7.2) discusses signed fields and replay. [RFC 9449 §11.1](https://www.rfc-editor.org/rfc/rfc9449.html#section-11.1) discusses the difficulty of enforcing single use across servers.
- [RFC 9943 §6.3](https://www.rfc-editor.org/rfc/rfc9943.html#section-6.3) describes how one statement can receive multiple receipts. [RFC 6973](https://www.rfc-editor.org/rfc/rfc6973.html) covers traffic analysis and data minimization. The fixtures draw on these distinctions without implementing those protocols.

**Next question.** Can reviewers reconcile repeated submissions without creating a persistent identifier that links activity across review periods?
