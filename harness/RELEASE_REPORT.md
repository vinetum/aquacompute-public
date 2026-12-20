# AquaCompute · Stage 10 release audit

**LOCAL_READY_NOT_DEPLOYED** · 2026-12-17–18 UTC · [PR #11](https://github.com/vinetum/aquacompute/pull/11)

> Historical snapshot. The [publication review](../docs/PUBLICATION.md) supersedes the licensing decision and details the privacy work still required before public access.

**What matters for a demo.** In an actual Typical run with seed 42 and 300 jobs, local-first completed 284 jobs and water-aware completed 285. Only 276 IDs were common. The dashboard correctly withheld an overall savings percentage. The useful result is the trade-off between placement and service. Neither total establishes an environmental improvement for equal work.

## Decisions

| Decision | Disposition | Requirement before proceeding |
| --- | --- | --- |
| Merge | Recommend review and merge once all final-head checks are green | Review the diff and [PR checks](https://github.com/vinetum/aquacompute/pull/11/checks). No unresolved high-severity defect found. This PR remains unmerged. |
| Public source | Hold | Owner must review historical identity exposure and decide visibility and licensing. No open-source or reuse claim. |
| Render deployment | Technically ready for an owner-controlled trial | Owner approves public exposure, GitHub access, workspace allowances and billing first. Free compute can still incur usage charges. |
| Public demo | Hold | No supplied or configured live URL. Require owner approval, live REL-01, wake/recovery and export checks, plus a decision on private source links before promotion. |

## Evidence by acceptance criterion

[TEST_PLAN](../docs/TEST_PLAN.md) defines 31 checks. All 30 applicable pre-deployment checks passed. REL-01 remains unverified. Test names below resolve under [backend/tests](../backend/tests/), [frontend/src/__tests__](../frontend/src/__tests__/) and [frontend/tests](../frontend/tests/).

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
| INF-05 | Validated [render.yaml](../render.yaml) against the [published schema](https://render.com/schema/render.yaml.json), SHA-256 `cd87c5fb74d74772a590c0c540acf9d5d80f541c676d945b876bed61e92a25dc`. One Free Docker service with `/api/health`. Dashboard validation remains pending. |
| OPS-01, 02 | Reviewed tracked history, image, logging and runtime. One worker, no app secrets, debug mode or durable store. See security and constrained observations below. |
| DOC-01 | Verified instructions against code, packaged output, API and downloads. The README now starts with a runnable example, distinguishes CSV from JSON and links to the model. Starter instructions are labeled historical. Corrected the roadmap's premature Render wording. |
| REL-01 | **NOT_VERIFIED**. No public HTML, assets, health response or live comparison tested. A GitHub link and service name do not establish a deployment. |

## Review findings and release risks

- **Browser regression, resolved.** [First CI run](https://github.com/vinetum/aquacompute/actions/runs/50161875800) and local Firefox 159 reproduced page crashes during axe evaluation. Local role-based table checks crashed too. A basic comparison and both downloads worked, so the crash was specific to the automated paths tested. Updating only Playwright and its two companion packages from 1.65.1 to 1.66.0 selected Firefox 162. The same tests passed. The exact upstream crash mechanism remains unconfirmed. HTML, CSS and JavaScript were byte-identical after rebuilding.
- **RT-01, medium, accepted limitation.** Very disparate binary64 weights can lose a tiny preference. Keep scales comparable. No precision guarantee or scheduler change. Reproducibility is within versioned synthetic assumptions. The model excludes time-varying cooling, withdrawals, idle/network and embodied impacts. No claims of measured liters, facility control or population benefit.
- **RT-05, low, residual trust.** Verified all 14 runtime and 23 development pins have hashes and all 179 npm lock entries have integrity metadata. CI authenticates the pinned Chainguard Python base with Cosign. Digest/hash integrity does not authenticate all tool or package publishers or sign the final image. Scans are time-limited. Logs may contain internal exceptions. Do not expose them publicly. Admission limits bound simulations. Protection from distributed traffic remains unverified.
- **RT-06, low, release decision.** GitHub reports private. No project LICENSE. Anonymous visitors cannot follow the dashboard's GitHub model, source and definitions links. The on-page equations are included in the compiled frontend. Owner decides whether to publish audited source, supply public methodology separately or clearly label restricted links. Licensing and visibility are distinct decisions. A private repository can support a Render build.
- **Publication privacy, owner review required.** All 29 pre-audit commits carry a personal email in Git metadata. Names and attribution would become visible. New commits use a GitHub no-reply address. Decide whether existing attribution is acceptable or publish a separately reviewed clean history. No history rewrite here. Of 245 baseline tracked files, no secrets, local environment values, database, installed dependencies or packaged build output were identified. Historical logs, inventories, public package-maintainer contacts and scan metadata warrant review before publication. Keep verification evidence intact in this PR.
- **Recruiter and engineer review.** The quickest proof is a reproducible run followed by a single constrained decision. The UI distinguishes rejected work from reduced consumption, explains conditional comparisons and supports inspection of rounded values through exports. Deep technical detail lives in the [model](../docs/MODEL_SPEC.md), [contract](../docs/API_SPEC.md) and [architecture](../docs/ARCHITECTURE.md). Drop any live or open-source claim until the relevant gate passes.

## Verification record

[Implementation run 50162738613](https://github.com/vinetum/aquacompute/actions/runs/50162738613) on PR head `f427aa5` passed all four jobs. GitHub tested merge checkout `e706d3a`. The [workflow](../.github/workflows/ci.yml) contains exact commands. See [STATUS](STATUS.md#phase-10) for local commands and [PR #11](https://github.com/vinetum/aquacompute/pull/11) for checks on the final documentation commit.

| Command or check | Observed result |
| --- | --- |
| `make setup lint-backend test`, `.venv/bin/python -m pip check`, `docker build --target backend-tests .` | 344 passed on Python 3.12 and 344 on production 3.15. One Starlette TestClient/httpx deprecation warning per suite. Lint and dependency check passed. |
| `npm --prefix frontend test`, `make lint-frontend typecheck build api-contract` and generated diff | 61 passed, lint, types, production build and contracts clean. |
| `npm --prefix frontend run test:browser` and `test:integration` | Chromium 6 + 18 passed. Also 6 + 3 each for Firefox and WebKit with `--browser` and integration filter `--grep 'complete reproducible user journey'`. The full Chromium checks remain mandatory. |
| `npm --prefix frontend audit --json`, `uvx pip-audit --strict --disable-pip --no-deps -r backend/requirements-dev.txt -f json`, `uvx bandit -r backend/app -f json` | No known npm or Python advisories at check time. pip-audit warned about no-deps mode. Checked the complete lock separately. Bandit exited 1 with one low B311 for the seeded synthetic RNG, appropriate for simulation. |
| Gitleaks 8.30.1, redacted history and archive scans | Git diff scan returned 0 findings. Full tracked-tree and 380 unique historical blob scans, including decompressed inventories, each returned 8 alerts. All eight were the same public GPG fingerprint in two image metadata fields across four archived scans. Verified against the [official Python Dockerfile](https://github.com/docker-library/python/blob/master/3.12/slim-bookworm/Dockerfile). No ignore rule or waiver. Pattern scanning cannot prove secret absence. |
| `docker build --no-cache --pull -t aquacompute:ci .`, Trivy 0.77.0 all severities | Image ID `sha256:1667f4230106c2c608f892e2f92c91e4b4c9f7ad8d5af6593d7e51e0e1b86bb6`, 82,639,229 bytes. DB 2026-12-17 19:10 UTC, zero known findings across 35 Wolfi and 14 Python packages. GitHub artifact 17168120313 matched ZIP SHA-256 `d495ada73405ed15f0f0647930b2b49d0f52222432b8a74769be63536caff983`. |

**Measured Docker limits.** The 0.5 CPU / 512 MiB suite passed 48 scientific replays in 12 cases plus 20 maximum repeats, eight slow readers, 408, disconnect, overload and recovery. On a separate kernel-enforced 0.1 CPU / 512,000,000 bytes / no-swap profile, startup to health took 6.344 s, warm Typical 300 took 0.938–0.965 s and the 2,000-job matrix took 5.373–5.769 s across presets. Peak cgroup charge through the matrix was 101,560,320 bytes. A concurrent comparison received 429, health took 500 ms, graceful stop took 5.009 s and restart took 6.029 s. No observed OOM or limit events. Seed 42, all three policies, 50 decisions each. Hardware, billing and wake behavior on Render remain unverified.

## Owner handoff

Review [costs, rollback and smoke instructions](../docs/RENDER_GUIDE.md) and workspace hours, bandwidth, pipeline minutes and billing first. Confirm the exact audited commit on main. Grant GitHub access only to this repository. Choose New → Blueprint → Connect → main → root `render.yaml`. Review one Free Docker service, no add-ons, command override or secrets. Keep Render's PORT, production settings and `/api/health`. Only the owner should choose Deploy Blueprint. Disable Blueprint Auto Sync separately from manual service deploys. Inspect Events and Logs, then test the actual HTTPS origin, assets, SPA reload, health, metadata, real POST, replay and downloads. Recheck after 15+ minutes idle. Record URL, commit and results before reconsidering REL-01.

## 75-second demonstration

- **0–15 s** — “Can routing compute differently change modeled water consumption without dropping work? These regions and their intensities are fictional.” Choose Typical, 300 jobs, seed 42 and run.
- **15–35 s** — Read completion counts and the parity label first. Point out direct cooling water and indirect electricity-related water. If IDs differ, explain that the matched subset can be biased. With equal IDs, interpret the displayed direction, including a possible increase or tie.
- **35–55 s** — Select a facility and a job with a decision preview. Compare feasible choices for the two policies. Show an actual constraint or tie-break. Open the methodology equations.
- **55–75 s** — Download JSON and CSV. Repeat the seed and check the scenario hash and totals. Switch to Heatwave and explain how cooling assumptions change while work stays fixed. Close with the synthetic boundary and absence of a global guarantee.

## Résumé bullets

- Built a Python/FastAPI and React/TypeScript simulator comparing three scheduling heuristics across eight synthetic data centers with workloads of up to 2,000 jobs.
- Implemented reproducible capacity tracking and per-job energy, water, carbon and cost accounting with completed-job identity checks for fair comparisons.
- Verified a single-service Docker build in GitHub Actions with bounded CPU and memory, scientific replay, browser workflows and image vulnerability checks.

## Interview questions

1. **Why use different energy bases for water?** WUE is in L per IT kWh here. For 2 IT kWh, PUE 1.5, WUE 0.4 and grid intensity 0.2, facility electricity is 3 kWh. Direct consumption is 0.8 L and indirect is 0.6 L. Applying PUE again to direct water changes its definition. The sum is illustrative.
2. **Can the water-aware policy lose?** Yes. An early placement can occupy slots needed later. Each policy sees the same immutable arrivals with its own slot ledger. It releases completed jobs first, filters infeasible sites, then ranks by score, latency and ID. Equal counts can hide different jobs. Matched work is a conditional subset.
3. **How does this fit a small instance?** Node compiles the UI during build. One non-root Python process serves static files and the same-origin API. A single permit bounds expensive comparisons, work runs off the async health path and excess clients receive 429. Downloads stay in the browser. Contention and cold starts remain possible.

## Five follow-ups in priority order

1. Resolve personal attribution, licensing and anonymous documentation access before public promotion.
2. With approval, repeat REL-01 and cold wake on the actual service, including export checks.
3. Test screen-reader navigation and downloads on physical mobile Safari and Android devices.
4. Evaluate a versioned weight-range warning with regression cases for RT-01.
5. Extend trusted publisher and build provenance checks for RT-05 as attestations become available.

Stop at Stage 10. Revisit `prompts/10_RELEASE_AUDIT.md` with an authorized live URL. Only after successful launch is `prompts/11_POST_LAUNCH.md` applicable.
