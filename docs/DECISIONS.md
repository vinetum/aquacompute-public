# Architecture decision record

| ID | Decision | Rationale | Revisit when |
| --- | --- | --- | --- |
| ADR-001 | MVP uses synthetic illustrative regions | real facility water usage is not reliably public; clear experimental control | validated datasets available |
| ADR-002 | One FastAPI web service serving built React | simple cross-origin-free Render free deployment | scale demands separate services |
| ADR-003 | No database or account system | ephemeral free filesystem and fast MVP | genuine multi-user durable experiments |
| ADR-004 | Two deterministic schedulers | enough for meaningful comparison and understanding | initial product and tests shipped |
| ADR-005 | Greedy online water heuristic, not global optimizer | honest interpretable model with fast runtime | advanced research phase |
| ADR-006 | Hard max 2,000 jobs per web request | bounded server work on resource-constrained host | measured performance and plan upgrade |
| ADR-007 | No API tokens or outside services | offline reproducibility and cost control | reliable sourced datasets needed |
| ADR-008 | Strict service parity needed for aggregate savings headline | avoid counting dropped workloads as environmental gains | rigorous counterfactual comparison developed |

Codex should append materially significant deviations with date, alternative and observed rationale; do not revise decisions silently.

## Stage 01 additions — 2026-11-12

- ADR-009: Move all starter contents to repository root, preserving Git history
  and the original placeholder README verbatim as `docs/ROOT_README.original.md`.
  This aligns automatic AGENTS discovery, prompt paths and Render build context.
- ADR-010: Use standard-library frozen settings, exact Python transitive pins,
  npm lockfile and plain CSS. FastAPI serves guarded static files and a SPA
  fallback; unknown API/asset paths return JSON errors. Production startup
  requires built assets; health explicitly reports the model unimplemented.
- ADR-011: Build-time Node only, non-root Python runtime, one Uvicorn worker.
  Optional build-secret CA trust supports cloud development proxies without
  disabling TLS or persisting session certificates. No services or database added.
