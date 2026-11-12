# Stage 02: scientific simulation engine and conservation tests

Act as computational-model engineer with responsibility for unit correctness. Read `docs/MODEL_SPEC.md` in full and pertinent `docs/ARCHITECTURE.md`, `docs/PRODUCT_SPEC.md`, `docs/TEST_PLAN.md`, plus prior implementation/status. Do not implement UI charts here.

Implement:

1. Typed, immutable synthetic facility and job models with strict finite-value validation, explicit units, provenance metadata, and stable IDs.
2. Exactly eight illustrative regional facilities with a versioned fixture and **fictional** plausible-but-not-claimed-as-measured model values. Make deliberate variance in PUE, WUE, grid-water intensity and capacity. Never describe them as real operator data.
3. Deterministic per-seed generation of 50..2,000 jobs (for later API validation), including origin, arrival, duration, energy demand, slot requirement, deadline, latency bound. Seed via a local RNG; freeze input so policies can compare identically.
4. Four actual scenario presets `typical`, `heatwave`, `scarcity`, `capacity`, each with real traceable input effects. For "scarcity," changing dimensionless water stress does not automatically mean physical water liters decrease; use either a visibly separate impact-weighting metric or adjust synthetic WUE with explicit premise. Do not call stress-weighted scores liters.
5. Great-circle distance and synthetic latency computation with explicit approximation label; time conversions between ms and minutes.
6. Reusable event-driven available-capacity bookkeeping and admission feasibility; release allocations when predicted jobs complete, enforce concurrency slots, deadlines and eligibility. No queue in v1.
7. Per-job energy, facility energy, direct and indirect water, total water, carbon and electricity cost calculations, plus aggregate reconciliation.

Independent validation within this phase:

- Build numerical hand-calculation tests with nontrivial WUE, PUE, grid water and carbon; prove formula dimensional consistency.
- Test stable repeated seed, site values, capacity overlaps, exact completion-time release, no feasible candidates, deadline/latency boundaries, no rejected-job resource accrual, no mutation across runs, nonfinite validation.
- Assert per-job and aggregate mass/energy accounting identities; use tolerances with documented units.
- Introduce an intentional local test fixture with a counterintuitive case (lower site WUE but higher **total** water due to high grid intensity) and verify calculation.
- Do not generate predetermined result percentages or choose a favorable random seed.

Run all model tests and document results. If a scientific assumption is unclear, choose simplest transparent interpretation and record it in `docs/DECISIONS.md` and tests. Gate FAIL on broken invariants. Then next `prompts/03_SCHEDULERS.md`.
