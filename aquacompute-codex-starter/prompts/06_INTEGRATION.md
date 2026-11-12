# Stage 06: integrate, make reproducible and demoable

Read `GOALS.md`, `docs/PRODUCT_SPEC.md`, `docs/API_SPEC.md`, `docs/MODEL_SPEC.md`, `docs/TEST_PLAN.md`, current code and `harness/STATUS.md`.

Wire everything end-to-end and close gaps rather than layering new features. Use the genuine engine/API/UI in one demonstrable request. Make JSON/CSV export reflect the **current comparison result**, with seed, scenario, model version, synthetic provenance, units, each policy's summary, parity and actual assignments or explicitly bounded details. CSV can be one row per job per policy with documented columns. Avoid silently exporting something different from what the UI shows.

Complete README for actual setup and commands, real architecture, algorithms, methodology, data assumptions, fairness caveats, demo walkthrough, testing and limits. Put screenshots in README only if captured from a real running build. Add example deterministic inputs without claiming example outputs until computed. Add link to repository only when known; a configurable link is fine but no invented domain. Ensure "How it works" content reflects actual behavior.

**Checkpoint A:** run backend test suite, frontend typecheck/build, and a full HTTP comparison from the running backend. **Checkpoint B:** read frontend result and exported file and reconcile sample summary/per-job numbers. **Checkpoint C:** inspect errors, empty state, mobile layout, no-savings and nonparity behavior. **Checkpoint D:** regression tests for any integration fixes.

Record actual outputs with PASS/FAIL/NOT_VERIFIED. Do not proceed if basic simulation, downloads or methodology disclosures are broken. Next `prompts/07_VERIFICATION.md`.
