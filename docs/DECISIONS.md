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

## Stage 02 additions — 2026-11-12

- ADR-012: Frozen, slotted standard-library dataclasses for Location, Facility,
  Job, Scenario, candidate/outcome and resource records; immutable nested tuples
  and versioned canonical SHA-256 identity. Strict numeric validation rejects
  booleans/coercion, nonfinite values, unknown eligibility and duplicate IDs.
  No new runtime dependencies or external datasets/services.
- ADR-013: Use a documented synthetic mixed-duration workload with energy
  derived from assumed slot power * runtime. Presets change facility inputs
  while preserving jobs for a fixed seed/count. Scarcity adjusts a hypothetical
  consumptive-intensity proxy at three regions; stress indices are not liters.
  Alternatives (real traces, weather/cooling dynamics, uncertainty) remain later.
- ADR-014: Policy-neutral sequential admission with one completion heap/site,
  release at exact completion including modeled transit, all feasibility reasons,
  zero rejected consumption, explicit runtime completion status and final drain.
  No facility-ranking policy is introduced here. Independent policy state is
  required later; identical rules do not imply identical stateful candidate sets.
- ADR-015: Aggregate only complete outcomes matching the declared immutable
  scenario; verify accepted resources against actual job/site equations. Report
  undefined ratios/empty latency as None; nearest-rank p95. Full-run resources
  are booked at admission, with idle/network/embodied impacts excluded. Reject
  arithmetic overflow before reserving capacity instead of outputting infinity.

## Stage 03 additions — 2026-11-12

- ADR-016: Implement a third normalized multi-objective greedy policy now, as
  explicitly requested by the user. This overrides earlier deferral of that
  backend policy; it does not authorize Pareto research, API or UI functionality.
- ADR-017: Per-arrival min/max normalization over feasible candidates only;
  water/carbon/cost/latency weights default equally and normalize to sum one.
  Constant ranges contribute zero. Subjective, set-dependent scores are
  dimensionless and not comparable across arrivals; no global optimality claim.
  Existing scientific accounting and hard feasibility rules are reused unchanged.
- ADR-018: Separate engines on one immutable snapshot, complete decision traces,
  conditional deadline compliance plus generated-work deadline service rate.
  Overall water-change values require exact completed-ID parity. Intersection
  metrics are explicitly conditional; undefined percentages stay null with
  warnings. Policy/config identity is versioned separately from fixture identity.

## Stage 04 additions — 2026-11-13

- ADR-019: Preserve the documented baseline/water_aware/comparison response
  shape and mandatory pair. A validated algorithms list may add multi_objective;
  single-policy-only requests conflict with the comparison contract and are 422.
  Weights require multi_objective. Undefined percentages remain null as required
  by MODEL_SPEC, despite conceptual API examples containing initial placeholders.
- ADR-020: Validate strict typed finite JSON, reject extra fields/duplicate keys,
  bound actual streamed bytes before FastAPI parsing; 16 KiB ingress, 2,000 jobs,
  50 trace previews/policy, 4 MiB egress, 5 s body and 10 s cooperative compute
  ceilings. Keep full job inputs once and complete compact outcomes/policy so
  future exports reconcile. No persistence or regeneration endpoint needed.
- ADR-021: One active computation per process, busy 429, async health remains
  available. Keep a shielded worker task/permit alive through caller cancellation;
  release only after actual completion/error. Optional policy-loop checkpoint
  provides cancellation-by-budget without changing formulas/ranking or returning
  partial schedules. Cooperative checks do not prove a hard CPU time ceiling.
- ADR-022: Source OpenAPI from Pydantic/FastAPI, commit its snapshot and generated
  TypeScript declarations. Update only the existing health client/message for
  the v1 health contract; no dashboard controls. Save a real local API example,
  not illustrative numerical response placeholders. Revalidate in Stage 07/09.

## Stage 05 additions — 2026-11-13

- ADR-023: Preserve the mandatory comparison pair, exposing only the existing
  optional multi-objective policy/weights. The user's Stage 05 request extends
  earlier backend-only UI deferral; no standalone scheduler route is invented.
- ADR-024: Alias generated TypeScript declarations and use the same OpenAPI
  schema for Ajv response checks. Fail closed on incomplete outcomes, false
  completed-ID parity or inconsistent policy/shared-ID identity. Backend results
  remain the sole source of scientific quantities and comparison percentages.
- ADR-025: Separate draft inputs, in-flight request, last successful run and
  failed-request retry state. Preserve result labels/provenance/downloads through
  edits and errors; no automatic rerun, fake progress, or persisted experiment.
- ADR-026: Lightweight HTML/CSS bars with table alternatives, conceptual facility
  nodes and paginated complete outcomes avoid a map/chart runtime dependency.
  First-N candidate traces remain explicitly bounded. JSON is the full archive;
  CSV is a precise flat outcome export with provenance and conditional basis.
  Neutral visual treatment for zero/negative/undefined changes prevents policy
  identity colors from implying a favorable outcome.

## Stage 07 audit additions — 2026-11-29

- ADR-027: Apply containment and filesystem-error handling to every static target,
  including SPA fallback. Malformed URL paths are 404, not 500; mispackaged
  symlinks cannot disclose outside files.
- ADR-028: Independently validate half-open capacity intervals and modeled latency
  when aggregating reports, including manually constructed rows. Valid engine
  outputs and formula/tie semantics are unchanged; Stage 06 fingerprints replay.
- ADR-029: Reject internally contradictory echoed parameters/run versions/trace
  disclosures before display. Preserve coherent returned-run identity and
  previous-result/draft behavior; no frontend scientific calculation or redesign.
- ADR-030: Record kernel evidence for requested resource limits; accepted Docker
  flags are not proof. Cold/warm and paired-control observations are bounded
  local evidence, not Render or production predictions.
- ADR-031: Apply available image fixes, retain full advisory evidence and block the
  gate on unresolved high-advisory triage. Application lockfile audits and green
  functional CI do not establish image security. No blanket vulnerability waiver.

## Focused Stage 07 security recovery — 2026-12-16

- ADR-032: Replace the vulnerable general-purpose Debian base with the maintained
  digest-pinned Wolfi/glibc Python runtime. Stable Debian still lacks fixes for
  eleven original IDs; the old shadow pins also disappeared from live APT.
  Remove unused admin-package families through the vendor's minimal runtime,
  retain patched functional stdlib libraries, and install unchanged locked binary
  wheels with pinned build-only uv. No scanner suppression or source-family waiver.
- ADR-033: Retain exact scientific fingerprint and API snapshot checks across
  interpreter changes. Alpine/musl roundoff failed replay, so was not selected.
  Python 3.15 compatibility uses explicit stat for malformed-path 404s and explicit
  existing HTTP descriptions; original tests/schemas/formulas remain intact.
- ADR-034: CI tests the production interpreter and checks the complete actual
  image against a current vulnerability database. Fail on any HIGH/CRITICAL or
  missing image/OS/locked-Python coverage. Preserve full raw scans and measurements
  before accepting remediation; a green functional build alone is insufficient.
