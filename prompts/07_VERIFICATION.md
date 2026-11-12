# Stage 07: test lead audit, no feature-chasing

Act as a test engineer who did not write the earlier code. Read `docs/TEST_PLAN.md` and `docs/MODEL_SPEC.md` first, then inspect actual code and `harness/STATUS.md`. Treat earlier stage PASS reports as **claims to verify independently**, not facts.

1. Run all backend tests, frontend lint/typecheck/build, API tests, Docker smoke if Docker available. Report exact commands, pass/fail counts and commands you could not run.
2. Trace scientific results backwards from a public JSON response to job-level equations and synthetic fixtures. Assert conserved totals.
3. Write and run additional **adversarial** boundary tests the original implementation did not anticipate: shared seed mutation, exact capacity release, no feasible sites, invalid finite numeric values, equal facility values, zero baseline, negative improvement, service nonparity, all jobs rejected, worst-case 2,000 jobs, simultaneous requests if possible.
4. Check TypeScript interfaces match actual API response. Exercise every button, control, chart, export and methodology reference. Verify mobile and keyboard accessibility where tools permit.
5. Inspect for embedded credentials, unsafe CORS, spurious server filesystem persistence, missing job bounds and repeated imports of heavy libs.
6. Measure cold/warm runtime and memory in a bounded local test if tools permit; report **observations**, not imagined Render timings.
7. Produce `harness/QA_REPORT.md` with severity-ranked findings, reproduction, affected paths, fixes and retest evidence.
10. Fix release-blocking defects within scope, re-run their tests, and report remaining limitations. Do not rewrite core algorithms merely to make the water-aware result appear beneficial.

**Gate:** no unaddressed critical/high correctness, security or false-claim issue; full available test suite green. Any unrun test must be `NOT_VERIFIED`, not implied PASS. Next `prompts/08_ADVERSARIAL_REVIEW.md`.
