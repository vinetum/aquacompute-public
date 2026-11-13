# Execution plan

The user manually invokes the prompts in `prompts/` in numeric order; these files are not automatic scripts. Codex executes actual coding work. No approval gate is needed for safe local repository edits. Ask before destructive actions, external-account operations, unplanned paid resources, changing project scope, or replacing significant existing work.

## Phase gates

- **00 Discovery:** inspect repository, map requirements to modules and tests; detect contradictions; create implementation plan and risk register in `harness/STATUS.md`.
- **01 Foundation:** Python/TypeScript buildable scaffolding and local commands; pass dependency/hello-world build checks.
- **02 Model:** dataclasses/Pydantic models, seed generation, time-slot capacity, facility conditions, equations; pass invariant tests.
- **03 Policies:** parity-controlled locality-first, water-aware and user-authorized normalized multi-objective greedy scheduling; pass deterministic, adversarial and matched-set comparison tests. No API/UI implementation in this stage.
- **04 API:** validated versioned API with error semantics; pass FastAPI integration tests.
- **05 UI:** functional dashboard consuming API; pass TS build and interface checks.
- **06 Integration:** real end-to-end scenario, exports, methodology, README; pass smoke test.
- **07 QA:** independent comprehensive correctness/test/performance/a11y/security inspection; fail until fixed.
- **08 Red-team:** attempt to disprove scientific and quantitative claims; fail until fixed.
- **09 Deployment:** Docker image and Render blueprint verification; final manual Render account creation.
- **10 Release:** verify actual deployed URL if provided; otherwise separate `LOCAL_READY` from `DEPLOYED_VERIFIED`; produce truthful resume materials.
- **11 Post-launch:** only after passing launch gate, choose next high-value feature.

## Required evidence

In `harness/STATUS.md` use: current phase, gate state, branch/commit when known, changed files, exact test/build commands with observed output, unresolved issues with severity, next stage. Preserve history. No imaginary passed tests.

## Definition of done

Follow `docs/TEST_PLAN.md`; a phase is not done if it only creates files but does not verify the stated behavior. At final gate verify scientific methodology, equal generated workload, limitation labels, clean compile, API function, and realistic Render constraints.
