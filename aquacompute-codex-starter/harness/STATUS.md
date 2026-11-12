# AquaCompute implementation status

**Overall state:** NOT_STARTED
**Current phase:** 00
**Last actual verification:** None, initial prompt kit only.
**Live deployment URL:** Not yet deployed.

## Stage results

| Phase | Gate | Verification evidence | Blocking issue |
| --- | --- | --- | --- |
| 00 | NOT_STARTED | None | None |
| 01 | NOT_STARTED | None | None |
| 02 | NOT_STARTED | None | None |
| 03 | NOT_STARTED | None | None |
| 04 | NOT_STARTED | None | None |
| 05 | NOT_STARTED | None | None |
| 06 | NOT_STARTED | None | None |
| 07 | NOT_STARTED | None | None |
| 08 | NOT_STARTED | None | None |
| 09 | NOT_STARTED | None | None |
| 10 | NOT_STARTED | None | None |

## Decisions and assumptions

- First public version is a reproducible **synthetic** simulator with two schedulers, not a real-world savings claim.
- Single Docker Render service and no database for v1.
- All scientific model invariants are in `docs/MODEL_SPEC.md`.

## Open risks

- End-to-end deployment depends on real GitHub/Render connections and cannot be inferred from local tests.
- Render Free spins down and has limited compute; load testing must be bounded.

## Evidence log

Append each completed stage as:

### Phase NN, date/time (if known)
- Gate: PASS / FAIL / NOT_VERIFIED
- Files changed:
- Commands run and observed outcome:
- What was actually verified:
- Unverified or blocked checks:
- High/medium/low defects:
- Next exact action:
