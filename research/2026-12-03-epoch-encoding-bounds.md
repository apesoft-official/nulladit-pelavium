# Scheduler epoch encoding boundary — 3 December 2026

**RESEARCH ONLY — NOT DEPLOYED.** See [NODSEL publication standard](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic).

Original NULLADIT engineering, Apesoft Canada. The scheduler configuration now rejects Boolean and non-integer epochs and values outside the unsigned eight-byte range already used by its existing encoding. No change to encoded valid values, traffic scheduling policy, encryption, reward logic or transport. Source commit `263f795676a56370b0053c2168c656c4aac225ea`; synthetic regression commit `7e2553ce3b297443e2d8d93dca8a443017df6fbe`. Tests exercise eight rejected and three valid boundary inputs. This note records test intent, not CI success. Based on prior documented research revision `945156bd1d287852b6d6488b8c97dfde8068c814`.

AGENTS.md, CONSTITUTION.md and docs/legal/weekly-2026-11-29.md reviewed. Only synthetic configuration values and opaque zero-filled tokens are used; no new collection, retention, disclosure, monitoring or personal data. Counsel review of actual production custody and cross-border data flows remains necessary. No claims of additional traffic privacy or Frankfurt readiness.

## Reference

Python Software Foundation. *Built-in Types*, Python 3.12 standard library documentation (3.12 series, 2023; accessed 3 December 2026), Numeric Types and int.to_bytes, https://docs.python.org/3.12/library/stdtypes.html#int.to_bytes. Documents integer serialization and the Boolean subtype; boundary validation and tests are original project work. No copied implementation or additional dependencies.
