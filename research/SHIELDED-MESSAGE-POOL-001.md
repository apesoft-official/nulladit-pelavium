# Shielded message pool experiment 001

**RESEARCH ONLY — NOT DEPLOYED. Messages only.**

The isolated candidate in `shielded_message_pool.py` accepts fixed-size opaque
envelopes from a trusted local fixture. It does not implement encryption, a
network transport, client integration, private information retrieval, verified
node admission, wallet authentication, or deployment authorization. The
canonical proposed-deployment scaffold remains fail-closed.

## Threat model and method

Two simulated nodes each issue independent 256-bit one-use fixture capabilities
for a single opaque recipient scope and one operation. Scope is selected by
the fixture issuer, not by retrieval callers. A token is a bearer secret:
theft before use is sufficient to exercise its scope. Provisioning is trusted
and local; exposing grant() as a network endpoint would violate this model.
The node stores the domain-bound hash of each grant and marks it spent under
the same lock used for lookup. Tombstones are bounded to 300 seconds and
vanish on restart; this is not durable or network-wide replay resistance.
No real identities, wallet addresses, message bodies or production secrets
are used. There is no pool listing method and no fee.

An authorized response has four randomly ordered 1024-byte slots, including
random dummy bytes for vacant slots. An actual client would authenticate and
decrypt its own envelopes locally using approved NODSEL encryption and reject
dummy slots; that adapter is not implemented. Tests use random opaque fixtures
rather than pretending these are encrypted user messages.

The size-only experiment covers five occupancy levels (0–4) and eight polls
per level. The expected response payload is 4096 bytes every time, excluding
framing. This measures application-level length, not wire traffic, timings,
cover traffic, cryptographic indistinguishability or relationship anonymity.
A real ciphertext repeated at multiple nodes or across polls is linkable to
observers who see it. A storage node can see its internal recipient scopes,
occupancy, requests and timing. Errors, admission pressure, delays, offline
behavior, collusion and endpoint compromise can leak information. Identical
response length does not hide the existence of requests.

## Resource and safety limits

Per simulated node: at most 128 stored envelopes, four per scope, 256 live
or spent-unexpired grants and 256 replay entries. Envelope and grant TTL
are at most 300 seconds. Expiry is logical removal, not guaranteed memory
erasure. All state is in memory; restarts lose it. No external services,
contracts, payments, mining, wallet signatures, production changes, or
third-party dependencies are used. The existing private shield-accounting
research is separate, not a source of authorization or a financial dependency.

## Next experiment

Use an independently reviewed existing NODSEL encryption adapter in an
isolated fixture to construct real authenticated-encrypted padded slots,
including client-side rejection of dummies and modified ciphertext. Then
measure timing and cross-poll linkability, design durable bounded replay and
issuer authentication, and run transport-level two-process adversarial tests.
Do not expose the fixture to the public network or promote it to NODSEL/NOMC
until approved, independently reviewed and verified.
