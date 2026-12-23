# AquaCompute

**Would routing AI workloads to a different data center reduce water use while serving the same jobs?** AquaCompute lets you test that question with eight fictional US facilities and a reproducible workload. Compare three greedy scheduling policies, inspect why each assignment was possible and export the evidence.

**[Launch AquaCompute](https://aquacompute-demo.onrender.com)** · [API health](https://aquacompute-demo.onrender.com/api/health) · [Live verification](harness/RELEASE_REPORT.md#live-render-verification)

Verified on Render on December 22, 2026. If you see Render’s wake-up page, leave the tab open. The Free service may take about a minute to start after inactivity.

All environmental impacts are synthetic estimates. The demo does not measure real facility savings or guarantee a global optimum.

[Release audit](harness/RELEASE_REPORT.md) · [Model and assumptions](docs/MODEL_SPEC.md) · [API contract](docs/API_SPEC.md) · [Render owner guide](docs/RENDER_GUIDE.md)

## Try the live demo

1. Keep **Typical**, **300 jobs** and **seed 42**. Enable **Multi-objective** to include all three policies, then select **Run comparison**.
2. Check which jobs finished. In the live test, local-first completed 284 jobs, water-aware 285 and multi-objective 277. Only 276 jobs were common to the first two policies, so the dashboard withheld an overall water savings percentage.
3. Inspect a job, switch policies and look for a capacity, latency or deadline constraint. Open **Methodology** for the equations. Download JSON for the full response or CSV for one row per job and policy.
4. Replay the same seed, then try Heatwave. The fixed-seed workload stays the same while facility assumptions change. The optional multi-objective policy lets you explore water, carbon, cost and latency preferences.

## Try it locally

From a terminal with Git, Docker and BuildKit, clone the
[AquaCompute source repository](https://github.com/vinetum/aquacompute-public). Skip the first two commands if you already have a checkout.

```bash
git clone https://github.com/vinetum/aquacompute-public.git
cd aquacompute-public
docker build -t aquacompute:local .
docker run --rm -p 127.0.0.1:10000:10000 aquacompute:local
```

Open [localhost:10000](http://127.0.0.1:10000). No credentials or database are required. The first build downloads public dependencies. The simulation runs without live data services.

## How it works

A React and TypeScript dashboard calls a same-origin FastAPI service. Python
generates one immutable scenario and runs each policy with independent capacity
state. The container serves the compiled interface and API with one Uvicorn
worker. See the [architecture](docs/ARCHITECTURE.md), [accounting equations](#architecture-accounting-and-comparison-basis)
and [test matrix](docs/TEST_PLAN.md).

Use comparable weight scales. Extremely small relative preferences can round
to zero in binary64. Review the [adversarial findings](harness/RED_TEAM_REPORT.md)
and [image remediation](harness/SECURITY_REMEDIATION.md) for the limits of testing.
The [implementation log](harness/STATUS.md) preserves earlier evidence.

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
after caller cancellation until it finishes. These safeguards do not guarantee response times.
Only the trusted app factory can lower the limits. No database or persistent experiment storage.

`make api-contract` regenerates docs/openapi.json and the checked-in
frontend/src/api/schema.d.ts using pinned openapi-typescript 7.13.0. This developer
command needs npm registry access; running the app does not. Check drift with
`.venv/bin/python scripts/export_openapi.py --check`. The frontend aliases these generated types and validates responses against the
same OpenAPI snapshot using Ajv. No parallel wire schemas or frontend scientific
calculations are used.

## Local development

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

This checkout includes the Dispatch Blue workbench. Run a comparison to see
completed-job parity before comparing water totals. Select a job in the decision
trace to inspect the same job across policies. On a phone, **Edit** returns to
the experiment. The published [release evidence](harness/RELEASE_REPORT.md)
applies to `6f34377`. This interface still needs separate live verification.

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
states. Run the integration journeys after building:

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
CI also runs the seven dashboard checks and three end-to-end journeys with
Playwright Firefox and WebKit. Install the corresponding Playwright browser
and dependencies, then run these from `frontend/` with
`PLAYWRIGHT_CHROMIUM_EXECUTABLE` unset, substituting `webkit` for `firefox` as needed.

```bash
npx playwright install --with-deps firefox
npm run test:browser -- --browser=firefox
npm run test:integration -- --browser=firefox --grep 'complete reproducible user journey'
```

Automated browser and axe checks cover a subset of accessibility.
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
completion. There is no queue, migration or preemption. The model excludes idle and network energy, embodied and supply-chain impacts,
dynamic cooling, water withdrawals and rebound effects. Published site WUE may
describe water usage on a different boundary. Here WUE is an invented
consumption proxy. See [definitions and source context](docs/SOURCES.md).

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
assumptions, service parity, shared-job membership, comparison basis and any
applicable headline change. The warning identifiers are in JSON.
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

### Verification commands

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

## Repository guide

- [Dashboard](frontend/src/) and [simulation](backend/app/simulation/) contain the product code.
- [Scientific tests](backend/tests/), [browser tests](frontend/tests/) and [verification scripts](scripts/) exercise the implementation.
- [Release report](harness/RELEASE_REPORT.md), [adversarial review](harness/RED_TEAM_REPORT.md) and [Docker measurements](harness/RENDER_READINESS.md) distinguish public HTTP checks from controlled container tests.
- [Development prompts](PROMPTS.md) and [original setup kit](START_HERE.md) document the project history. They are unnecessary for running the app.

## License and source access

AquaCompute's original code and documentation are available under the
[MIT License](LICENSE), copyright © 2026 vinetum. Retain the copyright and
permission notice when redistributing the software. Dependencies, vendor
artifacts and third-party materials retain their own terms. See the
[dependency review](docs/PUBLICATION.md#third-party-terms).

The compiled UI serves `/LICENSE.txt` and `/THIRD_PARTY_NOTICES.txt`.
The locally served [IBM Plex fonts](frontend/public/fonts/) include their
SIL Open Font License 1.1 notices alongside the font files.
The dashboard links to this repository. Historical PRs, raw security
archives and original CI logs remain private. The
[model](docs/MODEL_SPEC.md) and [sources](docs/SOURCES.md) are included in
the checkout. The [publication notes](docs/PUBLICATION.md) explain how
the history and release evidence were prepared.

## Render deployment and repeatable smoke checklist

The [live audit](harness/RELEASE_REPORT.md#live-render-verification) covers [`6f34377`](https://github.com/vinetum/aquacompute-public/commit/6f34377420a0249f50d820dae8183d6792f9c9fe).
Use this checklist for a future owner-approved deployment. See the
[detailed guide](docs/RENDER_GUIDE.md) for billing, recovery and rollback.

1. Confirm the approved commit on `main` and green CI. Check Render **Billing →
   Monthly Included Usage**, payment settings and build spend limit. Free compute
   can still incur bandwidth and build overages. Stop on unexpected costs.
2. In Render **Account Settings → Account Security → Git Deployment Credentials
   → Add credential**, grant GitHub access only to the approved deployment repository.
3. Choose **New → Blueprint → Connect**, name the Blueprint, select `main`
   and root `render.yaml`. Review one **Free** Docker Web Service,
   `aquacompute-demo`, context `.`, file `./Dockerfile`, health `/api/health`.
   Keep `APP_ENV=production`, `PYTHONUNBUFFERED=1`, `LOG_LEVEL=info`.
   Leave PORT to Render and keep the image command. Add no secrets or disks.
4. With authorization, choose **Deploy Blueprint**. Disable **Blueprint →
   Settings → Auto Sync** and confirm service auto-deploy is off.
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
