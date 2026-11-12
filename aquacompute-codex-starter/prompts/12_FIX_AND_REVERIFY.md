# Stage 12: focused root-cause defect repair

This is the recovery prompt when any earlier gate FAILS. Read `AGENTS.md`, the failing phase file, `harness/STATUS.md`, relevant `harness/QA_REPORT.md` or `harness/RED_TEAM_REPORT.md`, the exact failure log and related code/tests.

1. Restate observed failure without pretending to know root cause.
2. Reproduce with the shortest available test. If not reproducible, inspect environment differences and mark that uncertainty.
3. Determine root cause, list impacted invariants and implement the **smallest correct fix**; do not tune synthetic input values to make water-aware seem better.
4. Add a regression test that fails before the fix (where feasible) and passes after. Re-run targeted tests, affected integration, and relevant build steps.
5. Update failed gate status, report exact commands/outcomes and unresolved risks. Do not mark PASS if a core release criterion remains unchecked.
6. Tell the user which original prompt to rerun for full gate validation; proceed only if that gate now passes.

Do not launch a new feature or rewrite unrelated code while remediating.
