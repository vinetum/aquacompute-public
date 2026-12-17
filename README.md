# AquaCompute

## Stage 09 Render readiness

AquaCompute is a working local React/TypeScript dashboard over the Stage 04
FastAPI API. Configure a synthetic scenario, seed and workload; compare the
required local-first and water-aware policies, optionally adding a weighted
multi-objective heuristic. Inspect actual water/resource/service metrics,
fictional facilities and per-job feasibility traces, then download the displayed
run as JSON or CSV. No simulation runs automatically and no pre-run numbers are
invented. The model, scheduling behavior and API contract are unchanged.

All results are illustrative synthetic operational estimates. Exact completed-job
ID parity gates overall water changes; conditional matched-job comparisons are
qualified, and negative/zero results remain honest. This is not evidence of real
facility savings or a global optimum. Stage 07 is **PASS** after security
remediation: current image scans report zero known findings, full local/hosted
regressions and enforced resource/reliability checks pass. See
[harness/QA_REPORT.md](harness/QA_REPORT.md) for findings, fixes, exact
commands and observations, and [Stage 06 evidence](harness/INTEGRATION_REPORT.md)
for the predecessor. Stage 08 passes its bounded adversarial review: independently calculated
counterexamples and sustained resource observations preserve the scientific
invariants. Hosted tests/build/current scan and enforced .5 CPU/512 MiB/no-swap
checks pass; numerical weight and publication limits remain explicit. See
[harness/RED_TEAM_REPORT.md](harness/RED_TEAM_REPORT.md) for findings, numerical
weight limits and publication prerequisites.

**DEPLOYABLE_LOCALLY / RENDER_NOT_VERIFIED**. The packaged dashboard passes
local smoke checks. See [Stage 09 evidence](harness/RENDER_READINESS.md)
and the [owner deployment guide](docs/RENDER_GUIDE.md). Public release
remains pending. No Render service or verified live URL exists for this stage.

See [docs/MODEL_SPEC.md](docs/MODEL_SPEC.md#9-stage-02-implemented-synthetic-assumptions-synthetic-v1)
for exact distributions, four preset transformations, units and limitations.
`generate_scenario()` uses a local seeded RNG and creates a frozen, versioned
input snapshot. `CapacityEngine.evaluate_next()` reports feasibility; a caller
must supply a site to `decide()`—no scheduler is selected automatically in this
engine. Stage 03 `run_policy()` supplies that choice. `finish()` drains completion
events, and `aggregate_outcomes()` validates complete job/site resource totals.
`make test` exercises the model and foundation.

`app.simulation.compare.run_comparison()` generates one immutable scenario and
runs all three heuristics. Reports include resources, latency, completed jobs,
deadline compliance/service rates, decision traces and comparisons to local-first.
Normalized multi-objective weights default equally across water, carbon, cost
and latency; [MODEL_SPEC section 10](docs/MODEL_SPEC.md#10-stage-03-policies-and-fair-comparison-online-greedy-v1)
defines scaling and caveats. Overall water-change values are suppressed when
completed job IDs differ; matched changes cover shared jobs only. Greedy policies
can use more water. No global optimality or real-world savings are claimed.

### API v1

- `GET /api/health`: cheap process/API availability, model_version=v1.
- `GET /api/metadata`: actual defaults/ranges, algorithm choices, weights, units
  and synthetic assumptions.
- `POST /api/compare`: defaults to the documented baseline + water-aware pair;
  optionally include multi_objective with validated weights. All requested
  policies share one frozen scenario and execute independently.

With the server running at port 10000:

```bash
curl -sS http://127.0.0.1:10000/api/metadata
curl -sS -H 'Content-Type: application/json' --data-binary @docs/examples/compare-request.json http://127.0.0.1:10000/api/compare
```

See [docs/API_SPEC.md](docs/API_SPEC.md) for the authoritative contract,
[OpenAPI snapshot](docs/openapi.json) and [actual local response example](docs/examples/compare-response.json).
Both required policies must remain selected. Invalid inputs return safe 4xx;
valid but infeasible jobs are reported as rejected within HTTP 200 results.
Complete job inputs/outcomes support the client downloads; trace previews are
limited and marked. Scientific results replay identically; timing is observational.

One comparison per process, no waiting queue (429/Retry-After when busy), 16 KiB
request cap, 2,000 jobs, 50 detailed decisions/policy, 4 MiB response cap, 5 s
body receive and 10 s cooperative compute budgets. Oversized/timed-out results
return safe errors rather than partial science. The worker retains its permit
after caller cancellation until it finishes. These are local safeguards, not
proven Render performance. Limits can be lowered in the trusted app factory;
request clients cannot change them. No database or persistent experiment storage.

`make api-contract` regenerates docs/openapi.json and the checked-in
frontend/src/api/schema.d.ts using pinned openapi-typescript 7.13.0. This developer
command needs npm registry access; running the app does not. Check drift with
`.venv/bin/python scripts/export_openapi.py --check`. The frontend aliases these generated types and validates responses against the
same OpenAPI snapshot using Ajv. No parallel wire schemas or frontend scientific
calculations are used.

The project now lives directly at repository root. Specifications, prompts and
Stage 00 planning were retained; the original one-line root README is preserved
verbatim at [docs/ROOT_README.original.md](docs/ROOT_README.original.md).
See [harness/STATUS.md](harness/STATUS.md) for actual verification results.

### Local development

Requirements: Python 3.12+, Node 22.12+ (Node 22 used by Docker), npm and Make.
From the repository root:

```bash
make setup
make dev-backend
```

In another terminal, run `make dev-frontend`, then open http://127.0.0.1:5173.
Vite forwards `/api` to http://127.0.0.1:8000; no CORS configuration or secrets
are needed. Backend API docs: http://127.0.0.1:8000/api/docs.

Without Make: create `.venv` with `python3 -m venv .venv`, run
`.venv/bin/python -m pip install --require-hashes --only-binary=:all: -r backend/requirements-dev.txt`,
run `npm --prefix frontend ci`, then run
`cd backend && ../.venv/bin/python -m uvicorn app.main:app --reload --port 8000`
and `npm --prefix frontend run dev` in separate terminals.

### Verify and run the production app locally

```bash
make test
npm --prefix frontend run lint
npm --prefix frontend test
make typecheck
make build
make serve
```

`make serve` uses the compiled `frontend/dist` with a production configuration.
In another terminal: `python3 scripts/smoke_foundation.py` verifies health, HTML,
compiled assets and JSON 404s. The comparison endpoint can then be exercised
with the documented curl command above.

```bash
docker build -t aquacompute:local .
docker run --rm -p 10000:10000 -e PORT=10000 aquacompute:local
```

The image builds React with Node and runs Python only, as a non-root user with
one Uvicorn worker. It uses `0.0.0.0` and honors injected `PORT` (default 10000).
To test another port, use `-p 10001:10001 -e PORT=10001` and run
`python3 scripts/smoke_foundation.py --base-url http://127.0.0.1:10001`.

If a managed development proxy requires an extra certificate, use
`docker build --secret id=proxy_ca,src=/path/to/combined-ca-bundle -t aquacompute:local .`.
The certificate is mounted only during dependency installation, never copied
into the image. Normal builds and Render require no session-specific secret.

### Dashboard behavior and browser checks

The dashboard gets presets, defaults and limits from `/api/metadata`; the baseline
and water-aware pair stays selected as required by the API contract. Optional
multi-objective weights are nonnegative, finite and not all zero. Changing
settings does not relabel earlier results: their seed, preset, hashes and exact
request remain visible. Run applies the new settings; Reset clears results and
restores server defaults. Errors offer manual retry, including safe 422/429/503
messages. Bootstrap and comparison waits are bounded at 20/30 seconds; aborting a
request does not guarantee immediate server cancellation.

JSON retains the full API response and precision. CSV contains one complete job
outcome row per policy with unit-named fields, request parameters, input identity,
facility assumptions, provenance, comparison basis and preview counts. Neither
export regenerates a run. See [docs/UX_SPEC.md](docs/UX_SPEC.md#stage-05-implemented-dashboard)
for presentation, scientific interpretation and export limitations.

After `make setup` and `make build`, install a Playwright browser once with
`cd frontend && npx playwright install chromium`, then run from the root:

```bash
npm --prefix frontend run test:browser
```

The runner starts the actual production-mode FastAPI/static application on
127.0.0.1:10005. An already-installed compatible Chromium can be selected with
`PLAYWRIGHT_CHROMIUM_EXECUTABLE=/usr/bin/chromium`. Checks cover actual API-driven
results, KPI/accounting trace, decisions, JSON/CSV, responsive layouts, keyboard
operation, reduced motion, error recovery and axe checks of initial/result
states. The original Stage 05 checks remain intact. Run the additional Stage 06
journeys after building:

```bash
npm --prefix frontend run test:integration
```

This starts the production app on 127.0.0.1:10006 and a separate **test-only**
API on 10009. The latter injects invented negative/zero/nonparity/infeasible
inputs into the real engine and a controlled failure; it is never shipped as
a production scenario. Both suites accept `AQUACOMPUTE_TEST_URL=http://127.0.0.1:10001`
to target a running production Docker container for ordinary scenarios. They
check exports downloaded by the browser, repeated/draft/changed runs and
responsive use. Browser traces/screenshots are ignored local artifacts.
Automated Chromium/axe evidence does not replace a full accessibility audit.
Test-only adversarial responses can be recaptured with
`.venv/bin/python scripts/generate_ui_fixtures.py`; they use the real Python
engine and are never bundled as dashboard results.

### Architecture, accounting and comparison basis

The single Python/Uvicorn process serves compiled React assets, SPA fallback and
the API on the same port. Vite/Node is build-time only in Docker. Each comparison
generates one frozen scenario; independent capacity engines run the
requested policies, then the API serializes bounded outcomes and trace previews.
The browser renders those fields and exports the last successful response.
There is no runtime weather/service dependency, background queue or shared
mutable scheduler state.

For an accepted job, using the chosen fictional site's constants:

| Quantity | Equation | Unit |
| --- | --- | --- |
| Facility electricity | IT energy × PUE | kWh |
| Direct consumptive proxy | IT energy × site WUE | L |
| Indirect electricity-related water | Facility electricity × grid-water intensity | L |
| Total operational water | Direct + indirect | L |
| Operational carbon | Facility electricity × carbon intensity | kg CO2e |
| Electricity cost | Facility electricity × electricity price | USD |

Jobs arrive during a synthetic 120-minute window. The short/batch/long mixture is
65%/30%/5%, with class-specific durations, slot demands and energy; regional
origins, deadline slack and latency caps are invented distributions documented
in MODEL_SPEC section 9. Presets transform facility assumptions while retaining
the fixed-seed workload. Scarcity multiplies the Austin/Dallas/Phoenix site WUE proxy by 1.5; no
water-stress index is modeled or added to physical liters. Static constants are
illustrative proxies, not weather predictions or measured facility efficiencies.

Local-first chooses lowest feasible synthetic network latency. Water-aware chooses
lowest feasible direct + indirect liters. Multi-objective uses per-arrival
min–max normalization of feasible water/carbon/cost/latency with subjective
weights. All are online greedy heuristics; deterministic ties use latency/site
ID. Jobs start on arrival or are rejected, with slots reserved through modeled
completion. There is no queue, migration or preemption. Idle/network/embodied
impacts, withdrawals, rebound and real infrastructure are outside the boundary.

Compare completed **IDs**, not just counts. Different completed sets suppress
overall water change. Shared-job totals describe a selected subset under each
policy's own assignments and may be biased; they do not restore equal full-workload
service. Negative changes mean more modeled water; zero means no difference.
With zero baseline water, percentage change is undefined. Completed-job deadline
compliance is conditional on admitted work; also inspect rejection and
generated-work service rates.

### Downloads and a 90-second walkthrough

1. Open the dashboard; leave Typical / 300 jobs / seed 42 and run comparison.
2. Read each policy's direct/indirect water and completion count. Read the
   comparison qualification before interpreting any change. Inspect electricity,
   carbon, cost, deadline service and network latency in the metrics table.
3. Select a facility, then a job and policy to inspect actual feasibility and
   placement decisions. Only the first configured N jobs have candidate previews;
   all outcome rows remain available.
4. Open the methodology equations and assumptions. Download JSON and CSV.
5. Run the same settings again for identical scientific results (elapsed timing
   varies). Change seed, then try Heatwave; the new run replaces the displayed
   response. Draft edits alone never relabel the earlier download.

JSON is the full archive: raw parameters, versions/hashes, assumptions, units,
policy summaries, comparisons, all jobs/outcomes and bounded decision traces.
CSV is the documented flat alternative: **one row per job per policy**, including
rejections. Resource columns end in `_kwh`, `_l`, `_kg_co2e` or `_usd`; timeline
columns are minutes and network latency is milliseconds. Rows include input and
experiment hashes, version/provenance, `run_parameters_json`, chosen facility
assumptions, service parity, shared-job membership, headline change and warnings.
Sum resource columns by policy to reconstruct its summary; filter shared IDs to
reconstruct conditional matched totals. Blank means undefined, never zero by
default. CSV omits full unchosen-site records, boundary prose and candidate
traces: retain JSON for those. Exports include all outcomes, independent of
screen pagination/search, and never rerun the simulation.

For bounded local HTTP/resource observations against a running container:

```bash
.venv/bin/python scripts/verify_integration.py --base-url http://127.0.0.1:10001 --container aquacompute-integration --samples 3 --output /tmp/aquacompute-integration.json
```

This validates live OpenAPI, scientific replay, dimensions, capacity intervals and
job/site/matched conservation at 50/300/2,000 jobs across all presets. It records
actual HTTP elapsed time/response bytes and, when Docker access is available,
process RSS and cumulative high-water memory. Local observations do not establish
Render Free performance or an enforced CPU/RAM limit. Add `--verify-restart`
only when explicitly ready to restart the named local container after samples;
this also checks scientific replay and overlapping 200/429 admission.

### Stage 07 verification commands

`make lint-backend` uses the pinned dev Ruff. The new deterministic property sweep
uses independent Decimal equations and arrival ledgers; no property-testing
runtime dependency is required. Original tests remain intact.

```bash
make test
make lint-backend
npm --prefix frontend test
npm --prefix frontend run lint
npm --prefix frontend run typecheck
npm --prefix frontend run build
make api-contract
git diff --exit-code -- docs/openapi.json frontend/src/api/schema.d.ts
```

For a **new explicitly named local test container** after building the image:

```bash
.venv/bin/python scripts/smoke_container.py --image aquacompute:local --name aquacompute-qa --port 10001 --request-limits --keep-running --output /tmp/aquacompute-container.json
.venv/bin/python scripts/benchmark.py --base-url http://127.0.0.1:10001 --container aquacompute-qa --output /tmp/aquacompute-benchmark.json
.venv/bin/python scripts/probe_reliability.py --base-url http://127.0.0.1:10001 --container aquacompute-qa --output /tmp/aquacompute-reliability.json
docker stop aquacompute-qa
docker rm aquacompute-qa
```

The last two probes **restart that named container**. The smoke command preserves
an existing container instead of replacing it. It requests .5 CPU /512 MiB /no
swap but reports NOT_VERIFIED when kernel enforcement cannot be established;
`--require-limits` fails on that condition for capable CI hosts. Docker accepting
flags is insufficient proof. Cold means first comparison after process restart,
with host caches retained. Measurements are local/CI observations, not Render or
real-world savings benchmarks. No runtime Node, installed pip CLI/module,
database service or external API. The vendor includes a current ensurepip
bootstrap wheel; it remains covered by the image scan.

The Actions workflow covers backend/frontend/lint/types/contracts/production
build/browser and a separate enforced-profile container job with raw artifacts.
That job also runs backend tests on the production Python, rebuilds without
cache, scans all severities using checksum-pinned Trivy/current DB, and verifies
image identity plus OS/Python package coverage before rejecting any HIGH/CRITICAL
finding. `scripts/verify_image_scan.py` accepts the complete JSON scan and
`--image-id`; it has no advisory waiver or ignore list.

The production runtime now pins a maintained glibc-based Chainguard/Wolfi image
with Python 3.15; development Python 3.12+ remains supported and tested. Hash-locked
Python packages install as binary wheels using build-only pinned uv. Node is build
time only, and all three image references use digests. No shell/account-management
tools enter runtime. The numeric UID remains 10001; Python exec starts one worker
with the same PORT/LOG_LEVEL settings. Refresh digests deliberately and rerun image
scans plus scientific fingerprints. See the individual advisory dispositions and
full evidence in [SECURITY_REMEDIATION.md](harness/SECURITY_REMEDIATION.md).

To verify all backend tests on the actual production interpreter independently:

```bash
docker build --target backend-tests .
```

### Configuration and dependency updates

`.env.example` documents settings; `.env` is ignored and **not automatically
loaded**. Export values explicitly. `APP_ENV` accepts `development` (default)
or `production`; `LOG_LEVEL` defaults to `info`; `PORT` is read by the start
command; optional `STATIC_DIR` points to compiled assets. Development finds
`frontend/dist` automatically, while production defaults to `backend/app/static`
inside Docker and fails startup if `index.html` is missing. `make serve` sets
`STATIC_DIR` to the local build. Health reports `model_version=v1`,
`stage=api`, `simulation_available=true` without running a simulation.

Python `.in` files describe source constraints. Both `.txt` locks pin all
resolved dependencies and SHA-256 hashes. Follow the [refresh procedure](docs/RENDER_GUIDE.md#maintainer-checks-before-deployment).
Frontend dependencies use exact versions and `package-lock.json` with `npm ci`.
CI verifies the pinned Chainguard Python base signature before building.

There is no database, login, runtime external API or durable server data.
Use synthetic inputs only. No personal information is required. Keep error
logs private. The production container omits Uvicorn URL access logs.

## Original launch-kit plan and stage sequence

**Goal:** Ship a real, public, technically defensible AquaCompute v1, then expand it. This repository initially contains **instructions, specifications, prompts and deployment scaffolding**, not a finished application. Codex will write the application into `backend/` and `frontend/` in subsequent stages.

AquaCompute models how routing hypothetical AI compute jobs across geographically distributed fictional data centers changes **estimated operational water consumption** subject to capacity, deadlines and network-latency constraints. It is an educational simulation, not actual data-center control or evidence of real-world water savings.

## Original kit onboarding (historical; skip upload steps for this repository)

1. Create an empty GitHub repository, for example `aquacompute`.
2. Unzip this kit and upload **the contents of this folder to the root of that repository**, retaining directory structure. Upload the files, not the outer ZIP file. Alternatively clone the repository and copy these files in, then commit/push.
3. Open the connected repository in Codex (or locally with Codex in the repo root). `AGENTS.md` is the automatic repository guidance; the other Markdown prompts are **not** executed automatically.
4. Send the exact first Codex instruction:

   > Read `AGENTS.md`, `GOALS.md`, `PLANS.md`, `docs/PRODUCT_SPEC.md`, and `prompts/00_ORIENT_AND_PLAN.md`. Execute the instructions in `prompts/00_ORIENT_AND_PLAN.md`. Do not merely summarize the file.

5. Then send the following message **one stage at a time**, using the actual filename from the stage table below (for example `prompts/01_FOUNDATION.md`):

   > Read and execute `prompts/01_FOUNDATION.md` for the current phase. Inspect the current code and `harness/STATUS.md` first. Implement, test, self-review, fix critical issues, and update status with actual evidence. Do not stop after a plan.

   Exact filenames are in the stage table below. Do **not** paste every prompt into one Codex session at once. Each phase checks earlier work.
6. For any failed gate, run `prompts/12_FIX_AND_REVERIFY.md` with the failing phase and test evidence, then repeat the gate. For a new Codex session, run `prompts/13_CONTEXT_RESTORE.md`.
7. Once v1 passes its final audit, use Render Blueprint deployment as in `docs/RENDER_GUIDE.md`. **Only you** connect GitHub to your Render account and create the service. Codex can prepare code/configuration, but cannot assume your Render account actions succeeded.

## Phase sequence

| Order | Prompt | Output and cross-check |
| --- | --- | --- |
| 00 | `prompts/00_ORIENT_AND_PLAN.md` | Inspect, clarify implementation plan and acceptance tests |
| 01 | `prompts/01_FOUNDATION.md` | Generate scaffolding; verify Docker/build assumptions |
| 02 | `prompts/02_SIMULATION_ENGINE.md` | Deterministic jobs/facilities/accounting + invariant tests |
| 03 | `prompts/03_SCHEDULERS.md` | Baseline and water-aware policies + fairness tests |
| 04 | `prompts/04_API.md` | FastAPI contracts, validation, errors and tests |
| 05 | `prompts/05_FRONTEND.md` | Responsive React dashboard with real API data |
| 06 | `prompts/06_INTEGRATION.md` | End-to-end demo, downloads, method explanations |
| 07 | `prompts/07_VERIFICATION.md` | Regression, unit, accessibility, build, security and performance review |
| 08 | `prompts/08_ADVERSARIAL_REVIEW.md` | Independent skeptical review of science, code and claims |
| 09 | `prompts/09_RENDER_READINESS.md` | Production Docker image and Render verification |
| 10 | `prompts/10_RELEASE_AUDIT.md` | Final go/no-go and resume-ready proof |
| later | `prompts/11_POST_LAUNCH.md` | Carefully selected upgrades after launch |
| on failure | `prompts/12_FIX_AND_REVERIFY.md` | Root-cause remediation and retest |
| new session | `prompts/13_CONTEXT_RESTORE.md` | Rebuild state without relying on chat history |

## Directory map

- `AGENTS.md`: short, persistent Codex engineering rules.
- `GOALS.md`, `PLANS.md`: outcome and phase contract.
- `docs/`: product definition, quantitative model, architecture, APIs, UX, tests, Render and sources.
- `prompts/`: modular instructions to run manually in order.
- `harness/STATUS.md`: state tracked by Codex, initially `NOT_STARTED`.
- `Dockerfile`, `render.yaml`: production deployment scaffold, to be validated and adjusted during implementation.
- `.env.example`: safe sample configuration; not real secrets.

## v1 user journey

Open the live dashboard -> choose a scenario and job count -> run the same deterministic workload under baseline and water-aware schedulers -> compare **direct**, **indirect** and **total** modeled water, jobs served, deadline performance and latency -> inspect facilities and sample decisions -> export JSON/CSV results -> read methodology and assumptions.

## Explicit limits

No real customer workloads, physical water meters, paid APIs, user accounts, authentication system, durable experiment database, ML training, real-time weather, or production data center integration in v1. **No made-up improvements or guaranteed savings.** The initial eight sites and environmental values are synthetic and clearly labeled as such.

## Render deployment and smoke checklist

Only after release review and explicit owner approval, use the
[detailed guide](docs/RENDER_GUIDE.md). Creating the service publishes the app.

1. Confirm the approved commit on `main` and green CI. Check Render **Billing →
   Monthly Included Usage**, payment settings and build spend limit. Free compute
   can still incur bandwidth and build overages. Stop on unexpected costs.
2. In Render **Account Settings → Account Security → Git Deployment Credentials
   → Add credential**, grant GitHub access to `vinetum/aquacompute` only.
3. Choose **New → Blueprint → Connect**, name the Blueprint, select `main`
   and root `render.yaml`. Review one **Free** Docker Web Service,
   `aquacompute-demo`, context `.`, file `./Dockerfile`, health `/api/health`.
   Keep `APP_ENV=production`, `PYTHONUNBUFFERED=1`, `LOG_LEVEL=info`.
   Leave PORT to Render and keep the image command. Add no secrets or disks.
4. With authorization, choose **Deploy Blueprint**. Disable **Blueprint →
   Settings → Auto Sync** separately from service auto-deploy, already off.
   Match the SHA in **Events**, watch **Logs** for startup and wait for Live.
   Copy the actual HTTPS origin from the dashboard.

- [ ] Check `/api/health` and `/api/metadata` return 200 JSON and the dashboard,
      JS, CSS and a direct `/experiment/replay` refresh work on desktop and mobile.
- [ ] Run Typical with 300 jobs, seed 42 and all three policies twice. Check
      `POST /api/compare`, stable scientific output excluding timing, decision
      details, methodology, parity caveats, JSON and CSV downloads.
- [ ] Check usage, errors and recovery after 15+ minutes idle. A wake may take
      about a minute. Save exports locally. The service disk is ephemeral.
      For failures see the [rollback guide](docs/RENDER_GUIDE.md#diagnose-or-roll-back).

## Source of truth

If documentation conflicts: scientific correctness and safety invariants in `docs/MODEL_SPEC.md` -> v1 acceptance rules in `docs/TEST_PLAN.md` -> `GOALS.md` -> product/architecture/UI docs -> individual prompts. Flag any conflict in `harness/STATUS.md`; do not silently invent a resolution.
