# AquaCompute repository instructions for Codex

Build a real, publicly demoable, reproducible **educational simulation** of water-aware AI job scheduling. Keep the code and claims scientifically credible. Use `GOALS.md` for outcomes; `PLANS.md` for phase order; `docs/MODEL_SPEC.md` for quantitative invariants; other `docs/` only when relevant to the task.

## Non-negotiable invariants

1. Never fabricate measurements, test results, live deployments, algorithmic savings, or source citations.
2. Synthetic facilities, weather, intensities and network assumptions must be visibly labeled as **illustrative synthetic values**. Do not impersonate real data centers.
3. Identical seed and configuration produce identical generated jobs and environmental conditions across scheduling policies. Keep simulator deterministic with stable tie-breaks.
4. Physical quantities have explicit units. Site WUE is site water liters per IT kWh; PUE is facility kWh per IT kWh; grid-water intensity is grid water liters per facility kWh. Water-stress weighting is not physical liters.
5. Enforce capacity, eligibility, deadlines, network constraints and no jobs executing before arrival. Report rejected jobs; do not count rejected work as water saved.
6. If strategies complete different jobs, avoid a misleading raw percent-savings headline. Show service-level differences and matched-job comparisons, with caveats.
7. UI charts/cards must use actual API computations, not predetermined outcomes. All buttons must work or be omitted.
8. Treat Render Free as resource constrained: one process, bounded payloads, bounded compute, no durable local state and no paid dependencies for v1.
9. No real secrets in GitHub, no credential logging, no internet APIs required to run the demo.
10. Do not claim implementation, testing, readiness or deployment unless it was actually verified. If a command cannot be run in the environment, record `NOT_VERIFIED`.

## Development conduct

- Inspect existing files and `harness/STATUS.md` before changes. Do not overwrite useful implementation work.
- Preserve the stage's scope. Implement an entire **working vertical slice**, not merely mocks. Prefer simple, maintainable code over speculative abstractions.
- Add tests for scientific invariants, bug fixes and edge cases. Run relevant tests, type checks and builds after modifications and repair failures before reporting a pass.
- Use Python 3.12+, FastAPI/Pydantic, TypeScript/React/Vite; avoid unnecessary heavyweight backend dependencies. Pin/lock dependencies. Explicitly validate untrusted API requests.
- Do not push commits, provision paid services, alter external accounts or expose secrets without explicit user instruction.
- Record each stage outcome and exact commands/results in `harness/STATUS.md`, including blocked/unverified items and next actions. A review phase must identify evidence, not just say "looks good."
- If a serious unresolved issue remains, mark the gate **FAIL** and offer a focused remediation, not a false pass.

## Handoff format at end of each prompt

Provide: (1) implemented files/features, (2) tests executed and exact results, (3) defects and limitations, (4) `PASS/FAIL/NOT_VERIFIED` gate decision, (5) exact next prompt filename. Keep status consistent with repository evidence.
