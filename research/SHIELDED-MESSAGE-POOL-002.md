# Shielded message pool experiment 002

**RESEARCH ONLY — NOT DEPLOYED. Messages only.**

An opt-in SQLite fixture ledger records node-local keyed envelope-digest tombstones
before the in-memory pool accepts a submission. The default in-memory path is
unchanged. Use a different random 32-byte fixture key and separate temporary
database for each simulated node. Reuse that key and database across a simulated
restart. No scope, token, message, raw envelope or unkeyed envelope hash is
persisted by the ledger. No third-party dependency, network interface, contract,
financial feature or production configuration is added.

The reservation uses a serialized SQLite write transaction, a 300-second horizon,
and a 256-entry cap. Full storage rejects rather than evicts live reservations.
An observed backwards wall clock, mismatched key or unavailable database blocks
submission. Reservations can survive failed delivery; a fresh attempt with
identical bytes is deliberately denied during the horizon. The pool is still
in-memory; accepted messages and grants do not survive restart. Tests exercise
separate connections, not independent physical operators.

This is not durable global replay protection, end-to-end message deduplication,
or a trusted persistent store against a compromised operator. Forward clock jumps,
database replacement or snapshot rollback, key loss, deleted database files and
host tampering are outside its guarantees. SQLite can retain deleted bytes in
pages or journals; logical expiry is not secure erasure. Expiry requires local
maintenance or another ledger operation. A compromised node with its local key
can correlate digest candidates, see occupancy and expiry metadata, or bypass
the ledger. Never export fixture state or apply it to real users.

A negative privacy experiment intersects eight fixed-length responses with one
unchanged synthetic envelope. The test expects the same genuine slot to be
identifiable by an observer who sees response payload bytes even though all
responses are 4096 bytes. This is a deliberately demonstrated limitation, not a
successful anonymity test. Transport encryption can hide payload bytes from some
observers but not a hostile relay; it does not resolve timing or relationship
privacy.

NODSEL's public documentation does not establish executable source-to-release
parity. Do not copy private cryptographic source into public research or invent
a substitute production encryption adapter. The next experiment should use an
explicitly approved, source-matched authenticated-encryption fixture with
independent endpoint keys, tamper rejection and a malicious-relay test. Maintain
the fail-closed deployment scaffold and NOMC/NODSEL separation.
