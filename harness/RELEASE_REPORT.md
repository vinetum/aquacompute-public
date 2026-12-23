# AquaCompute · Stage 10 release audit

**PUBLIC_DEMO_VERIFIED** · December 22, 2026 UTC · [Open the demo](https://aquacompute-demo.onrender.com) · [Public source](https://github.com/vinetum/aquacompute-public)

The live dashboard served a reproducible comparison using three policies. For Typical, seed 42 and 300 jobs, water-aware completed one more job than local-first, but only 276 completions overlapped. Overall water savings were correctly withheld. Matched-job differences describe a selected subset and cannot establish equal-service savings.

**Scope of this evidence.** The 31 checks below cover `6f34377`. Dispatch Blue
corrects the Methodology wording in source. See [implementation checks](STATUS.md#dispatch-blue)
for the redesign. Public verification of that revision remains outstanding.

## Live Render verification

The owner reports Docker on Render Free at [`6f34377`](https://github.com/vinetum/aquacompute-public/commit/6f34377420a0249f50d820dae8183d6792f9c9fe). The endpoint does not expose a Git SHA. The live CSS, JavaScript and both license files matched the local build byte for byte. Metadata, OpenAPI and both tested Typical responses matched that revision, excluding response timing. All four [GitHub Actions](https://github.com/vinetum/aquacompute-public/actions/runs/50903665992) jobs passed on that SHA.

| Public check | Observed result |
| --- | --- |
| Dashboard and routing | A fresh Chromium session loaded the app at 22:21 UTC. HTML, JS, CSS, health and metadata returned 200. Direct navigation and reload at `/experiment/replay` worked on desktop and mobile. Missing API and asset paths returned JSON 404. |
| API and replay | `GET /api/health` reported `simulation_available=true`. Metadata listed four synthetic presets. Two identical `POST /api/compare` requests returned 200 with identical inputs, assignments, decisions and totals after removing only `timing`. A 2,001-job request returned 422. |
| Accounting and feasibility | The [independent audit](../scripts/verify_integration.py) checked 300 and 2,000 jobs across all policies. It reconciled energy, direct and indirect water, carbon and cost for jobs, sites, policies and matched subsets. Rejections had zero consumption. Eligibility, deadlines, latency and overlapping slot use passed. |
| Browser journeys | Five [Playwright tests](../frontend/tests/e2e/comparison.spec.ts) passed against the public origin. At 1,440, 834 and 390 px they checked facility and job inspection, methodology, seed changes, weighted replay, Heatwave, displayed metrics, downloads and axe checks. Browser offline and retry preserved the last successful run. These are emulated Chromium viewports. |
| Exports | Downloaded JSON equaled the API response. CSV values, identifiers, units, matched subsets and suppressed percentages reconciled to the same runs. The 2,000-job Capacity case exported 6,000 policy rows. Only ten rows rendered on the first page. |
| Public source | Signed-out browser visits to the dashboard's repository, model and source links, plus the MIT license, returned 200. RT-06 is resolved for this independent repository. Keep the [original history](../docs/PUBLICATION.md) private. |

### Observed performance

| Seed 42, three policies | Client observation | Server timing |
| --- | --- | --- |
| Typical, 300 jobs, 10 previews per policy | 1.836 s and 1.230 s for two HTTP requests | 1.247 s and 0.831 s |
| Typical, 2,000 jobs, 50 previews per policy | 7.653 s for one HTTP request, 3,578,273 response bytes | 6.900 s |
| Capacity, 2,000 jobs, 50 previews per policy | 7.681 s from browser action to results, including automation | Not measured separately |

These observations cover individual requests from one client. The API response limit is 4 MiB. Pretty-printed JSON and CSV files are generated separately in the browser and can be larger. Request times include network overhead. No sustained throughput or uptime guarantee follows.

### Cold-start recovery

The audit sent no traffic from 22:24:30 to 22:40:30 UTC. At 22:40:32 a fresh Chromium session received Render’s “SERVICE WAKING UP” page (HTTP 503). Three browser requests were aborted during the automatic refresh cycle. The first application HTML returned 200 at 17.54 s and the dashboard was ready at **19.11 s** without manual intervention. A separate health check returned 200 in 0.180 s. The 300-job comparison returned 200 in 1.721 s and matched the pre-idle response excluding timing. This was one observed wake. Other visitors and internal service events were outside the audit’s visibility.

### Interpreting the live result

| Policy | Completed out of 300 | Shared with local-first | Mean latency | Facility electricity |
| --- | ---: | ---: | ---: | ---: |
| Local-first | 284 | 284 | 12.51 ms | 124.71 kWh |
| Water-aware | 285 | 276 | 33.52 ms | 127.43 kWh |
| Multi-objective | 277 | 270 | 21.05 ms | 124.67 kWh |

All completed jobs met their deadlines. The policies completed different sets of jobs, so neither comparison qualified for a headline water percentage. Values are synthetic model outputs.

## Evidence by acceptance criterion

[TEST_PLAN](../docs/TEST_PLAN.md) defines 31 checks. The 30 pre-deployment checks passed in the earlier audits. Public testing closed REL-01, completing all 31 criteria. Test names below resolve under [backend/tests](../backend/tests/), [frontend/src/__tests__](../frontend/src/__tests__/) and [frontend/tests](../frontend/tests/).

| ID | Evidence and conclusion |
| --- | --- |
| SCI-01 | `test_accounting.py`, `test_qa_science.py` hand and independent Decimal cases confirm IT kWh × PUE for facility kWh, IT kWh × WUE for direct L and facility kWh × grid intensity for indirect L. Carbon and cost use facility kWh. Reconciled with [methodology](../frontend/src/components/Methodology.tsx). |
| SCI-02, 03 | `test_integration_contract.py`, `test_reproducibility.py`, `test_schedulers.py` verify one frozen input, separate engines, seed/order replay and deterministic latency/site-ID ties. Changes to presets retain jobs and change site assumptions. |
| SCI-04, 05 | `test_capacity.py`, `test_feasibility.py` and independent event ledgers test half-open slot reservations, exact release, eligibility, latency and finish by deadline. Admission occurs at arrival. No queue or lookahead. |
| SCI-06, 07 | `test_accounting.py` and [live HTTP audit](../scripts/verify_integration.py) verify rejected jobs consume zero, all jobs are represented and job, site, policy and matched totals reconcile. Inspect on-time share of generated work alongside admitted-job compliance. |
| SCI-08, 09 | `test_comparison.py`, `test_red_team.py`, `comparison-ux.test.tsx` and browser counterexamples cover equal counts with different IDs, zero baseline, identical intensities, negative changes and selection bias. Only exact ID parity permits aggregate change. |
| SCI-10 | `test_qa_science.py` independently ranks candidates over 25 seeds. Local-first minimizes feasible latency, water-aware minimizes feasible direct plus indirect liters, and optional weighted scores normalize over feasible choices. A two-job counterexample disproves global optimality. |
| API-01, 02, 03 | `test_api.py`, `test_api_compare.py`, `test_qa_security.py` and Docker HTTP checks verify real health, metadata and comparisons, JSON 404s, strict inputs, error envelopes and bounds. |
| API-04, 05, 06 | `test_limits.py`, `test_api_compare.py` and live probes verify replay excluding timing, 16 KiB input, 4 MiB output, 50 decisions per policy, 2,000 jobs, 5 s body and cooperative 10 s compute limits, cancellation-safe admission, 429 and recovery. |
| API-07 | OpenAPI regeneration, checked example, generated TypeScript diff and live schema comparison passed. No wire change. |
| WEB-01, 02 | TypeScript and Vite passed. `dashboard.spec.ts` and `comparison.spec.ts` exercised the real API, charts, job decisions, facilities and methodology. |
| WEB-03, 04 | Dashboard, comparison, export and contract suites cover empty, loading, failure, offline, retry, draft edits and unfair comparisons. JSON archives the response including warnings. CSV has one row per job per policy, chosen site, units, parameters, hashes and comparison basis. Downloads reconcile to the displayed run. |
| WEB-05 | Keyboard, form, reduced-motion, chart alternatives, table scroll and axe checks at 1440, 834, 390 and 320 px. Automated coverage is limited to tested states. No WCAG certification or physical device claim. |
| INF-01, 02, 03, 04 | Clean hosted production build and [container probes](../scripts/smoke_container.py) verify non-root runtime, real API, assets, SPA fallback, port 10000 and injected 10001, health, replay and restart. |
| INF-05 | Validated [render.yaml](../render.yaml) against the [published schema](https://render.com/schema/render.yaml.json), SHA-256 `cd87c5fb74d74772a590c0c540acf9d5d80f541c676d945b876bed61e92a25dc`. One Free Docker service with `/api/health`. Private Render settings require owner confirmation. |
| OPS-01, 02 | Reviewed tracked history, image, logging and runtime. One worker, no app secrets, debug mode or durable store. See security and constrained observations below. |
| DOC-01 | Verified instructions against code, packaged output, API and downloads. The README now starts with a runnable example, distinguishes CSV from JSON and links to the model. Starter instructions are labeled historical. Corrected the roadmap's premature Render wording. |
| REL-01 | **PASS**. The [public URL](#live-render-verification) loaded compiled assets and executed real comparisons. See [commands and results](STATUS.md#live-release-checks). |

## Review findings and release risks

- **Browser regression, resolved.** First CI run (private archive) and local Firefox 159 reproduced page crashes during axe evaluation. Local role-based table checks crashed too. A basic comparison and both downloads worked, so the crash was specific to the automated paths tested. Updating only Playwright and its two companion packages from 1.65.1 to 1.66.0 selected Firefox 162. The same tests passed. The exact upstream crash mechanism remains unconfirmed. HTML, CSS and JavaScript were byte-identical after rebuilding.
- **RT-01, medium, accepted limitation.** Very disparate binary64 weights can lose a tiny preference. Keep scales comparable. No precision guarantee or scheduler change. Reproducibility is within versioned synthetic assumptions. The model excludes time-varying cooling, withdrawals, idle/network and embodied impacts. No claims of measured liters, facility control or population benefit.
- **RT-05, low, residual trust.** Verified all 14 runtime and 23 development pins have hashes and all 179 npm lock entries have integrity metadata. CI authenticates the pinned Chainguard Python base with Cosign. Digest/hash integrity does not authenticate all tool or package publishers or sign the final image. Scans are time-limited. Logs may contain internal exceptions. Do not expose them publicly. Admission limits bound simulations. Protection from distributed traffic remains unverified.
- **Dashboard wording, low.** The deployed Methodology panel retains a pre-launch sentence saying deployment and performance are unverified. This report supersedes that statement for the specific live checks above. The deployment and application code were unchanged by this audit.

## Earlier verification record

These historical results describe the private development history and local tests. The [public source run](https://github.com/vinetum/aquacompute-public/actions/runs/50903665992) is the CI evidence for the deployed revision.

Implementation run 50162738613 (private archive) on PR head `f427aa5` passed all four jobs. GitHub tested merge checkout `e706d3a`. The [workflow](../.github/workflows/ci.yml) contains exact commands. See [STATUS](STATUS.md#phase-10) for local commands and PR #11 (private archive) for checks on the final documentation commit.

| Command or check | Observed result |
| --- | --- |
| `make setup lint-backend test`, `.venv/bin/python -m pip check`, `docker build --target backend-tests .` | 344 passed on Python 3.12 and 344 on production 3.15. One Starlette TestClient/httpx deprecation warning per suite. Lint and dependency check passed. |
| `npm --prefix frontend test`, `make lint-frontend typecheck build api-contract` and generated diff | 61 passed, lint, types, production build and contracts clean. |
| `npm --prefix frontend run test:browser` and `test:integration` | Chromium 6 + 18 passed. Also 6 + 3 each for Firefox and WebKit with `--browser` and integration filter `--grep 'complete reproducible user journey'`. The full Chromium checks remain mandatory. |
| `npm --prefix frontend audit --json`, `uvx pip-audit --strict --disable-pip --no-deps -r backend/requirements-dev.txt -f json`, `uvx bandit -r backend/app -f json` | No known npm or Python advisories at check time. pip-audit warned about no-deps mode. Checked the complete lock separately. Bandit exited 1 with one low B311 for the seeded synthetic RNG, appropriate for simulation. |
| Gitleaks 8.30.1, redacted history and archive scans | Git diff scan returned 0 findings. Full tracked-tree and 380 unique historical blob scans, including decompressed inventories, each returned 8 alerts. All eight were the same public GPG fingerprint in two image metadata fields across four archived scans. Verified against the [official Python Dockerfile](https://github.com/docker-library/python/blob/master/3.12/slim-bookworm/Dockerfile). No ignore rule or waiver. Pattern scanning cannot prove secret absence. |
| `docker build --no-cache --pull -t aquacompute:ci .`, Trivy 0.77.0 all severities | Image ID `sha256:1667f4230106c2c608f892e2f92c91e4b4c9f7ad8d5af6593d7e51e0e1b86bb6`, 82,639,229 bytes. DB 2026-12-17 19:10 UTC, zero known findings across 35 Wolfi and 14 Python packages. GitHub artifact 17168120313 matched ZIP SHA-256 `d495ada73405ed15f0f0647930b2b49d0f52222432b8a74769be63536caff983`. |

**Measured Docker limits.** The 0.5 CPU / 512 MiB suite passed 48 scientific replays in 12 cases plus 20 maximum repeats, eight slow readers, 408, disconnect, overload and recovery. On a separate kernel-enforced 0.1 CPU / 512,000,000 bytes / no-swap profile, startup to health took 6.344 s, warm Typical 300 took 0.938–0.965 s and the 2,000-job matrix took 5.373–5.769 s across presets. Peak cgroup charge through the matrix was 101,560,320 bytes. A concurrent comparison received 429, health took 500 ms, graceful stop took 5.009 s and restart took 6.029 s. No observed OOM or limit events. Seed 42, all three policies, 50 decisions each. These Docker measurements describe controlled tests. Render internals and billing require owner access.

## Owner handoff

Use the [Render guide](../docs/RENDER_GUIDE.md) to confirm the deploy event, health path, startup logs, actual instance settings, usage, billing limits and both automatic update controls. Check for unexpected restarts or errors during the verification window. Keep account data private. No new deployment is needed for documentation edits.

## 75-second demonstration

- **0–15 s** — “Can routing compute differently change modeled water consumption without dropping work? These regions and their intensities are fictional.” Choose Typical, 300 jobs, seed 42 and run.
- **15–35 s** — Read completion counts and the parity label first. Point out direct cooling water and indirect electricity-related water. If IDs differ, explain that the matched subset can be biased. With equal IDs, interpret the displayed direction, including a possible increase or tie.
- **35–55 s** — Select a facility and a job with a decision preview. Compare feasible choices for the two policies. Show an actual constraint or tie-break. Open the methodology equations.
- **55–75 s** — Download JSON and CSV. Repeat the seed and check the scenario hash and totals. Switch to Heatwave and explain how cooling assumptions change while work stays fixed. Close with the synthetic boundary and absence of a global guarantee.

## Résumé bullets

- Built and deployed AquaCompute with FastAPI, React, TypeScript and Docker on Render, comparing three scheduling heuristics across eight synthetic data centers.
- Implemented deterministic scheduling with capacity, latency and deadline constraints, plus per-job water, electricity, carbon and cost accounting that checks completed-job identities before reporting savings.
- Verified live simulations of up to 2,000 jobs, reconciled 6,000 exported policy rows and tested reproducible browser workflows at desktop, tablet and mobile widths.

## LinkedIn project description

Can moving AI workloads reduce water use while still serving the same jobs? I built [AquaCompute](https://aquacompute-demo.onrender.com) to explore that question. Run three scheduling strategies on a shared synthetic workload, inspect individual placement decisions and export the results. The simulator shows when different completion sets make a savings claim misleading. [Source code](https://github.com/vinetum/aquacompute-public)

## Interview questions

1. **Why use different energy bases for water?** WUE is in L per IT kWh here. For 2 IT kWh, PUE 1.5, WUE 0.4 and grid intensity 0.2, facility electricity is 3 kWh. Direct consumption is 0.8 L and indirect is 0.6 L. Applying PUE again to direct water changes its definition. The sum is illustrative.
2. **Can the water-aware policy lose?** Yes. An early placement can occupy slots needed later. Each policy sees the same immutable arrivals with its own slot ledger. It releases completed jobs first, filters infeasible sites, then ranks by score, latency and ID. Equal counts can hide different jobs. Matched work is a conditional subset.
3. **How does this fit a small instance?** Node compiles the UI during build. One non-root Python process serves static files and the same-origin API. A single permit bounds expensive comparisons, work runs off the async health path and excess clients receive 429. Downloads stay in the browser. Contention and cold starts remain possible.

## Five follow-ups in priority order

1. After an approved deployment, verify the revised Methodology text on the public site.
2. Repeat the idle recovery check with owner-side event timestamps after a future deployment.
3. Test screen-reader navigation and downloads on physical mobile Safari and Android devices.
4. Evaluate a versioned weight-range warning with regression cases for RT-01.
5. Extend trusted publisher and build provenance checks for RT-05 as attestations become available.

Stage 10 ends here. Stage 11 requires a separate request.
