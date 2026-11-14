# AquaCompute

## Current implementation: Stage 05 frontend dashboard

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
facility savings or a global optimum. Stage 06 integration review and later
release/deployment audits have not been invoked. There is no deployed demo URL.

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
`.venv/bin/python -m pip install -r backend/requirements-dev.txt`,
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
states. This is Stage 05 smoke coverage, not the complete Stage 06/07 integration
or accessibility audit. Browser traces/screenshots are ignored local artifacts.
Test-only adversarial responses can be recaptured with
`.venv/bin/python scripts/generate_ui_fixtures.py`; they use the real Python
engine and are never bundled as dashboard results.

### Configuration and dependency updates

`.env.example` documents settings; `.env` is ignored and **not automatically
loaded**. Export values explicitly. `APP_ENV` accepts `development` (default)
or `production`; `LOG_LEVEL` defaults to `info`; `PORT` is read by the start
command; optional `STATIC_DIR` points to compiled assets. Development finds
`frontend/dist` automatically, while production defaults to `backend/app/static`
inside Docker and fails startup if `index.html` is missing. `make serve` sets
`STATIC_DIR` to the local build. Health reports `model_version=v1`,
`stage=api`, `simulation_available=true` without running a simulation.

Python `.in` files describe source constraints; `.txt` files pin every resolved
dependency. Regenerate using `uv pip compile backend/requirements.in
--python-version 3.12 --output-file backend/requirements.txt` and the analogous
command for `backend/requirements-dev.in`. Commit both resolved files after
testing. `uv` is needed only to regenerate pins, not to run the app. Frontend
dependencies use exact versions plus `package-lock.json`; install using `npm ci`.

There is no database, login, runtime external API or durable server data.
`render.yaml` defines one Free Docker web service with `/api/health`. Render
account setup, current plan/schema checks, real cold-start/resource measurements
and public deployment remain unverified; release engineering is Stage 09.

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

## Rendering/deployment notes

The Dockerfile builds the Stage 01 foundation; the complete simulator still requires subsequent stages. The Render Free tier can spin down on idle, has limited CPU/RAM and ephemeral filesystem. The planned simulator will export results locally instead of relying on a server database. See `docs/RENDER_GUIDE.md` and the current official documentation linked there.

## Source of truth

If documentation conflicts: scientific correctness and safety invariants in `docs/MODEL_SPEC.md` -> v1 acceptance rules in `docs/TEST_PLAN.md` -> `GOALS.md` -> product/architecture/UI docs -> individual prompts. Flag any conflict in `harness/STATUS.md`; do not silently invent a resolution.
