# Stage 03: genuine scheduling policies, fairness and explanation

Read `docs/MODEL_SPEC.md`, `docs/TEST_PLAN.md`, `GOALS.md`, current model code/tests and `harness/STATUS.md`. Your task is **implementation and independent cross-check** of the prior engine, not writing algorithm marketing copy.

Implement two deterministic online policies over a single frozen generated scenario:

- `local_first`: each arrival chooses the feasible site with minimum synthetic network latency, tie by site ID.
- `water_aware`: chooses feasible site minimizing predicted `E_IT*WUE + E_IT*PUE*GWI`, tie by latency then site ID.

Each policy must independently maintain its own capacity state. Neither can read future jobs to improve choices. Record per-job chosen/rejected result, reason and a concise explanation grounded in actual candidate scores/constraints. At minimum keep enough trace to reconstruct top candidates and the winner. Reject when no feasible facility; no silent queues or discarded jobs.

Implement comparison calculations:

- identical generated inputs/scenario identity across strategies;
- totals, per-site breakdowns, jobs accepted/rejected, service parity by identical accepted-job IDs, and matched-completed-job subset;
- suppress misleading overall water-savings percent if strategies accepted different work; optionally return explicitly labeled shared-job percent;
- allow negative improvement to appear honestly;
- preserve units and robust zero denominators.

**Independent review before concluding:** manually work through two small fixtures and compare algorithm choice with hand-derived costs. Explicitly try to disprove the heuristic's benefit under constrained capacity, equal intensities, service nonparity and one-zero-water cases. Check whether future availability changes make water-aware aggregate results unexpectedly worse, and treat as possible legitimate outcome, not something to edit away.

Write deterministic unit/integration tests and run them. Fix bugs uncovered in stage 02; log exact evidence. Gate PASS only if both schedulers are real and fairness checks tested. Next `prompts/04_API.md`.
