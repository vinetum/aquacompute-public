# AquaCompute implementation and verification plan

Stage 00, 2026-11-12. All implementation paths and tests below are PLANNED.
Stage 03 addendum, 2026-11-12: the user explicitly adds a normalized
multi-objective backend policy and requires a feature PR targeting main. Its
documented water/carbon/cost/latency weighting and parity checks join the original
two-policy stage; API/UI scope remains deferred. Original phase history and
acceptance mappings below remain applicable.
Nothing below asserts runnable code or a passing application test. Resolve
conflicts in order MODEL_SPEC -> TEST_PLAN -> GOALS -> product/architecture/UX
-> prompts. Status, decisions, numerical example and risks are in STATUS.md.

Paths below are relative to the intended project root after stage 01 moves the
starter contents to repository root. Preserve the specifications/prompts during
that move; replace only the one-line root README. Do not perform that move in 00.

## File-by-file stages and gates

| Stage / depends on | Files to create or update | Tests and exit evidence |
| --- | --- | --- |
| 01 / 00 | Root-normalize existing kit; add `.gitignore`, `.dockerignore`, `.env.example`; `backend/app/__init__.py`, `main.py`, `api.py`, `schemas.py`, pinned `requirements.txt` and dev lock/requirements; `backend/tests/test_api.py`; `frontend/package.json`, `package-lock.json`, tsconfig files, `vite.config.ts`, `index.html`, `src/main.tsx`, `App.tsx`, base CSS; align Dockerfile/render.yaml/README | Executable health, JSON API 404, production static serving, Vite dev proxy, empty shell labeled not yet simulated; Python smoke, clean npm install, TS/build and Docker build/smoke. No model stubs masquerading as results. |
| 02 / 01 | `backend/app/simulation/{__init__,models,fixtures,generator,latency,engine,accounting}.py`; `backend/tests/test_{models,fixtures,accounting,capacity,feasibility,reproducibility}.py`; MODEL_SPEC/DECISIONS with chosen generation ranges/scenario transforms | Frozen input schemas, eight sites/four presets, event ledger and pure calculations. Independent hand math, nonfinite/coordinate/range checks, overlap sweep, exact boundaries, rejected resources, stable snapshot/hash and aggregate tests. |
| 03 / 02 | `simulation/policies.py`, `compare.py`; `backend/tests/test_{schedulers,comparison,reproducibility}.py`; MODEL_SPEC/DECISIONS clarification | Shared feasibility function with separate policy states; deterministic candidate traces, exact ID parity/intersection, oracle for greedy minimum, tie/zero/negative/nonparity fixtures. Work through two small schedules by hand. |
| 04 / 03 | `api.py`, `schemas.py`, `main.py`, `app/limits.py`; `backend/tests/test_{api,limits}.py`; API_SPEC with concrete fields/units/null reasons and export rows; metadata | Three endpoints produce actual engine results; strict input/finite/body/count validation; one admitted comparison, busy rejection/cooperative deadline; typed finite JSON, stable error envelopes. Canonical repeated result excluding timing, row/summary reconciliation, OpenAPI checks and size budget. |
| 05 / 04 | `frontend/src/api/client.ts`, `types.ts`, `App.tsx`; `components/{Controls,Comparison,WaterChart,FacilityDiagram,DecisionInspector,Methodology,ExportButtons}.tsx`; `styles/dashboard.css`; `src/export.ts`; `frontend/src/__tests__/{dashboard,exports}.test.tsx`; UI test dependencies/scripts locked | API-derived controls/data, Run/Reset/retry, loading/error/empty states, negative/zero/nonparity labels, keyboard/contrast/text charts, inspector and eight-site diagram. Real exports. TS/build plus UI state tests, trace KPI to server math. |
| 06 / 05 | Wire backend/frontend contracts and exports; `frontend/tests/e2e/comparison.spec.ts`; README local commands, equations, limits and 90-second demo; fix discrepancies in API_SPEC/UX_SPEC | Real running API/UI, inspect a job, JSON/CSV reconciliation, seed rerun and changed seed/preset, invalid/error paths and mobile/keyboard smoke. Screenshots only from actual build. |
| 07 / 06 | `.github/workflows/ci.yml`; expanded backend/UI/E2E regressions; `scripts/benchmark.py`, `scripts/smoke_container.py`; `harness/QA_REPORT.md` | Independently run backend, lint/type/build, browser/a11y and available Docker checks; adversarial boundaries and simultaneous requests; default/max workload time, response bytes, peak RSS, cold/warm observations. Severity-ranked findings fixed/retested. |
| 08 / 07 | `harness/RED_TEAM_REPORT.md`; minimal counterexamples in `backend/tests/test_red_team.py`; targeted fixes with regression evidence | Recheck units, constants/provenance, immutable inputs, constraints, real vs model claims, matched-set bias, exports, request attacks and production artifact. At least three executed minimal counterexamples; no high unresolved issues. Prefer fresh review session. |
| 09 / 08 | Dockerfile, render.yaml, .dockerignore, RENDER_GUIDE/README, `scripts/smoke_container.py`, status evidence | Current official Blueprint/plan review, pinned production installs, actual image build/size, health/root/asset/compare, nondefault PORT and restart; measured 300/2,000 jobs and bounded concurrency. Mark Render NOT_VERIFIED until actual external proof. |
| 10 / 09 | `harness/RELEASE_REPORT.md`, README/status; resume/demo material grounded in observed evidence | Reconcile all acceptance IDs below and reports. Pick NOT_READY, LOCAL_READY_NOT_DEPLOYED or PUBLIC_DEMO_VERIFIED. Verify real URL if available; no invented metrics or external account actions. High issues => stage 12 remediation; only then consider stage 11. |

## Acceptance coverage: every TEST_PLAN ID

| ID | Planned implementation | Planned test/evidence location and stage |
| --- | --- | --- |
| SCI-01 | accounting.py | test_accounting.py: nontrivial PUE hand example; stage 02 |
| SCI-02 | generator.py, models.py, compare.py | test_reproducibility.py: both policies receive equal frozen snapshot; 02/03 |
| SCI-03 | generator.py, latency.py, policies.py | test_reproducibility.py and test_schedulers.py: repeat, stable tie and serialization; 02/03 |
| SCI-04 | engine.py | test_capacity.py: independent interval sweep, simultaneous arrival and exact release; 02 |
| SCI-05 | engine.py, models.py, latency.py | test_feasibility.py: eligibility, ms/min conversion, exact deadline/latency, one/full site; 02 |
| SCI-06 | accounting.py, engine.py | test_accounting.py and test_feasibility.py: zero rejected resources, null assignment; 02 |
| SCI-07 | accounting.py, compare.py | test_accounting.py and test_comparison.py: job->site->policy component sums; 02/03 |
| SCI-08 | compare.py, schemas.py, Comparison.tsx, export.ts | test_comparison.py, test_api.py, dashboard/exports.test.tsx: unequal accepted ID sets, even if counts equal; 03–06 |
| SCI-09 | policies.py, compare.py | test_schedulers.py: identical intensity control with equal work; test_comparison.py: equal intensities with unequal service cannot imply efficiency improvement; 03 |
| SCI-10 | policies.py, engine.py | test_schedulers.py: independent exhaustive candidate oracle, latency/site tie order; 03 |
| API-01 | api.py, schemas.py | test_api.py: health 01; metadata and real compare 04 |
| API-02 | schemas.py, limits.py | test_api.py/test_limits.py: wrong types/bools, seed limits, 49/50/2,000/2,001, NaN/Inf, extra/unbounded fields, streaming oversized body; 04 |
| API-03 | main.py, api.py | test_api.py: JSON 404 before SPA fallback; 01/04 |
| API-04 | generator.py, compare.py, schemas.py | test_api.py: repeated scientific payload equality excluding timing; 04 |
| WEB-01 | frontend package.json, tsconfig, source | `npm run typecheck`, `npm run build`, CI evidence; 01/05/07 |
| WEB-02 | client.ts, Controls.tsx, App.tsx | e2e/comparison.spec.ts: actual POST and displayed response, not mocked charts; 06 |
| WEB-03 | Comparison.tsx, App.tsx | dashboard.test.tsx: idle/loading/error/retry/reset/empty/nonparity/negative/zero; real smoke in 06 |
| WEB-04 | export.ts, ExportButtons.tsx | exports.test.tsx + e2e/comparison.spec.ts: selected-run JSON/CSV values, units, metadata, no pre-run download; 05/06 |
| WEB-05 | components, dashboard.css | e2e/comparison.spec.ts: mobile/keyboard/labels/text table/reduced motion, axe and manual contrast; 05–07 |
| INF-01 | Dockerfile, dependency locks | `docker build -t aquacompute:local .`; logs in status 01/09 |
| INF-02 | main.py static serving, Dockerfile | scripts/smoke_container.py: GET root/actual asset/health and missing assets; 01/09 |
| INF-03 | Dockerfile CMD | scripts/smoke_container.py + nondefault PORT=10001 container; 09 |
| INF-04 | full engine/api/static bundle | scripts/smoke_container.py: genuine POST compare and reconciliation; 09 |
| INF-05 | render.yaml | current official Blueprint schema/tool validation or explicit NOT_VERIFIED; status 09 |
| OPS-01 | .dockerignore, main.py, limits.py, dependencies | QA_REPORT.md: secret/debug/CORS/persistence/external-call inspection; 07/08 |
| OPS-02 | engine.py, limits.py | scripts/benchmark.py: 300/2,000 jobs across presets, time/RSS/bytes; test_limits.py: busy/task cleanup/deadline; 04/07/09 |
| DOC-01 | README, Methodology.tsx, SOURCES/API_SPEC/MODEL_SPEC | QA_REPORT/RED_TEAM_REPORT: equations, limits, actual commands, source honesty; 06–08 |
| REL-01 | actual deployed artifact | RELEASE_REPORT.md: user-provided/configured real URL root/assets/health/compare/exports smoke; 10 only if available |

## Additional MODEL/PRODUCT acceptance not lost in the ID matrix

| Requirement | Planned implementation and verification |
| --- | --- |
| Exactly eight named regions, finite unit-tagged fixtures/provenance | fixtures.py/models.py; test_models.py/test_fixtures.py asserts IDs, bounds, coordinates, capacities, provenance (02) |
| All four presets genuinely affect inputs; scarcity is not stress liters | fixtures.py; test_fixtures.py compares documented parameters under same seed; scenario version/hash in response and UI (02/04/05) |
| Default 300/42, bounded seed/count, metadata-driven controls | schemas.py/api.py/Controls.tsx; test_api.py and dashboard.test.tsx verify defaults and request mapping (04/05) |
| No cross-policy mutation or global RNG; changed seed generally changes workload | models.py/generator.py; test_reproducibility.py compares multiple fixed seeds and before/after hashes, never a probabilistic one-pair assertion (02/03) |
| No queue, no future knowledge, time release, short duration/deadline extremes | engine.py/policies.py; test_capacity.py/test_feasibility.py append future jobs and assert prior decisions unchanged (02/03) |
| True equal-count/different-ID and empty shared-set fairness | compare.py; test_comparison.py computes ID intersection manually; null unmatched headline and zero-denominator percentages (03/04) |
| Greedy heuristic may lose, lower WUE can have higher total water | policies.py/accounting.py; test_schedulers.py and test_red_team.py hand counterexamples, no favorable seed selection (03/08) |
| Energy/carbon/cost plus accepted/rejected/deadline/latency summaries | accounting.py/schemas.py; test_accounting.py/test_api.py assert sums, acceptance rate, mean/p95/max over accepted only, null empty denominators (02/04) |
| Interactive facility data and sampled actual explanations | FacilityDiagram.tsx/DecisionInspector.tsx; dashboard.test.tsx and E2E select site/job and compare real candidate scores/failure reasons (05/06) |
| Clear synthetic banner, methodology equations, boundary exclusions, known repo link | Methodology.tsx/App.tsx/README; UI assertion and manual review; use actual https://github.com/vinetum/aquacompute (05/06) |
| Export reproduces selected run, explains trace sampling | Complete compact jobs/outcomes plus versioned input identity and assumptions; JSON includes units/parity/full summaries; CSV one row per policy/job with provenance and documented columns; tests verify shared IDs and displayed totals (04–06) |
| Resource exhaustion/timeouts/safe errors and one process | limits.py/api.py/Dockerfile; test_limits.py verifies capped streaming input, busy 429, safe timeout, exception cleanup, health responsive during compute; measure output budget (04/07/09) |
| Accessible charts, usable mobile, honest zero/negative/nonparity states | components/CSS; dashboard.test.tsx, E2E keyboard/viewport/axe/manual evidence (05–07) |

## Verification execution plan (not yet executed)

After stage 01 root normalization, scripts/paths must match these commands or the
plan/docs must be updated together. Pin test tools in a dev dependency file and
frontend package-lock.json. Do not install or run an entire future suite in 00.

```bash
python -m pytest backend/tests -q
npm --prefix frontend ci
npm --prefix frontend run lint
npm --prefix frontend run typecheck
npm --prefix frontend run test -- --run
npm --prefix frontend run build
npm --prefix frontend run test:e2e
python scripts/benchmark.py --job-counts 300 2000
docker build -t aquacompute:local .
docker run --rm --name aquacompute-smoke -p 10001:10001 -e PORT=10001 aquacompute:local
python scripts/smoke_container.py --base-url http://localhost:10001
```

Run container smoke from a second terminal/session; stop/remove test resources
afterwards. Record exact observed outputs/counts and measurement conditions.
Local performance does not prove Render performance. Validate official Render
schema/terms in 09; live deployment is a separate manual account step and 10 gate.
Use stage 12 on failed gates, not scope expansion. Mark unavailable checks
NOT_VERIFIED and retain evidence rather than turning them into PASS.
