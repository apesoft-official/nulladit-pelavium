# Genuine admission input validation — 3 December 2026

**RESEARCH ONLY — NOT DEPLOYED.** [NODSEL publication standard](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic).

Original NULLADIT engineering, Apesoft Canada. Reuse the existing read-only admission-clock validator before the participant dictionary lookup, so malformed directions (including unhashable built-in objects) are rejected uniformly rather than raising incidental dictionary errors. Invalid clocks are rejected before participant lookup. Source commit `8b1add68f4138432d972048f7be204eef317cd12`; regression commit `8dc84b69bfc21c23f429bbe04c68d6176efb35ff`. Tests assert unchanged ordinary accounting and participant state for invalid inputs. The new branch is based on the exact previous documented clock-order revision `7e29789e5e0041b0e0650163f29aac76506eb97a` rather than overwriting another research branch. This note does not establish CI execution or success.

No changes to cryptography, wire framing, cover allocation policy, rewards or deployment. The 25%-of-total ceiling remains unchanged in source. No new privacy claim or measurements of real network traffic. Read AGENTS.md, CONSTITUTION.md and the 29 November 2026 Canadian-law research note; tests use only synthetic tokens, timestamps and zero-byte fixtures. No additional personal-data collection, retention or disclosure. Production data custody, retention and scope require qualified counsel review.

## Reference
[1] Python Software Foundation. *Built-in Types*, Python 3.12 standard library documentation (3.12 series, 2023; accessed 3 December 2026), Mapping Types — dict, https://docs.python.org/3.12/library/stdtypes.html#mapping-types-dict. Reference for dictionary key requirements and built-in type behavior; the validation change and tests are original project work. No external code copied or dependency introduced.
