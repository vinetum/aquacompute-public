# Stage 08: skeptical independent referee review

IMPORTANT: Prefer a fresh Codex session for this stage. You are now an adversarial scientific/software reviewer, not a defender of prior decisions. Your goal is to find mistakes in AquaCompute's numerical claims, scheduling fairness and implementation. Prior report claims are untrusted until tested.

Read `docs/MODEL_SPEC.md`, `docs/SOURCES.md`, `docs/TEST_PLAN.md`, API response/schema, engine/policies/frontend, `harness/QA_REPORT.md` if present and `harness/STATUS.md`.

Conduct an explicit **attempt to falsify** each claim:

- Is WUE applied to IT energy rather than facility energy? Is GWI applied to facility energy rather than IT energy? Are energy, water, latency and carbon units consistent? Is grid water double counted?
- Are the eight facility inputs presented as fictional everywhere? Does the interface mistake regional risk indices or withdrawals for liters of consumption? Are PUE/WUE constants accurately described as simplified assumptions?
- Are both schedulers given identical immutable job inputs? Does any RNG, mutation or sorting leak across runs? Are constraints truly enforced under overlapping jobs and near deadlines?
- Does "optimized" mean online greedy per-arrival and NOT globally optimal? Can aggregate outcomes get worse? Are those outcomes displayed honestly?
- If a strategy rejects jobs, do totals and water-saving language avoid counting dropped work as success? Are shared-job comparisons actually computed from intersections of accepted job IDs?
- Can a hostile public request consume unreasonable memory/CPU or create a 500 error? Are there leaked secrets, external network dependencies or vulnerable debug settings?
- Do exports match dashboard numbers? Are UI pages/buttons real, not decorative? Does Render Docker deploy what tests exercised?

Construct at least three **minimal counterexample fixtures** designed to break the model and run them (or document exact reason impossible): (1) nearby site is thirstier but selected by locality baseline, (2) optimizer's lower direct WUE loses to higher indirect grid-water, (3) different completion set makes aggregate saving language invalid. Add regression tests for bugs.

Publish `harness/RED_TEAM_REPORT.md`: findings with severity, file/line where possible, reproduction, validation evidence, fixed vs open status, and explicit go/no-go. Do not sign off based solely on tests written by earlier stages. Fix and rerun high issues or record gate FAIL. Next `prompts/09_RENDER_READINESS.md` only after passing.
