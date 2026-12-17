# Technical architecture and folder contract

## Deployment-first design

Stage 01 status: root layout, health route, static serving, dev proxy and an honest
React shell are implemented. Stage 02 now implements the simulation models,
fixtures, generator, latency, neutral capacity engine and accounting paths in
the target tree below. Stage 03 adds `policies.py` and `compare.py` for three
independent greedy runs on one snapshot with parity-controlled comparison.
Stage 04 exposes typed health/metadata/compare routes. `service.py` projects
existing library results into explicit schemas; `limits.py` bounds streamed JSON
bodies and compute/output budgets. A single admitted thread keeps the async
health path responsive; no persistent worker service/queue is introduced.
Only an optional per-job deadline callback was added to the existing policy
runner; default choices/accounting are unchanged. Configuration is in `backend/app/config.py`; production fails fast
without built `index.html`. API docs/OpenAPI live under `/api/docs` and
`/api/openapi.json`. The container uses a non-root user and one Uvicorn worker.

Stage 07 security recovery replaces the general-purpose Debian runtime with a
digest-pinned, maintained Wolfi/glibc Python image (observed vendor Python 3.15).
A separate pinned uv build stage installs only binary wheels from complete
SHA-256 locks; it contributes only Python dependencies to runtime. Node builds
the frontend and is absent afterward. Final image has no shell/account tools,
installed pip CLI/module, compiler or uv. Vendor ensurepip bootstrap wheel remains
in OS scan coverage. UID/GID 10001, root-owned source, PORT/default 10000 and
LOG_LEVEL are preserved; a shell-free Python exec starts Uvicorn as PID 1.
The opt-in `backend-tests` target and CI run the full suite on that interpreter;
development Python 3.12 is also tested. CI checks complete current vulnerability
evidence and exact scientific replay. See harness/SECURITY_REMEDIATION.md for the
version/compatibility evidence and maintenance limitations.

Stage 09 CI checks the pinned Python base signature against Chainguard's release
identity. Uvicorn retains lifecycle and error logs with access logging disabled.
The Blueprint uses manual service deploys from main. Blueprint auto-sync is an
independent dashboard setting. The [readiness report](../harness/RENDER_READINESS.md)
separates Docker observations from unverified Render hosting.

**One Docker web service**, to fit a free-tier Render instance. Node builds the React assets during Docker image creation, then exits. Python FastAPI serves `/api/*`, `/api/health` and compiled React static assets on the same origin. No mandatory database or paid APIs. Frontend dev server proxies `/api` to Python locally.

```text
Browser / React TypeScript
        | same-origin JSON POST /api/compare
        v
FastAPI request validation -> deterministic scenario generator
        |                         |
        |                         +--> frozen jobs and site assumptions
        v
policy 1 baseline schedule     policy 2 water schedule
        |                         |
        +------> accounting <-----+
                      |
             report + job explanations
                      |
           JSON response / CSV export
```

## Target source tree Codex creates

```text
backend/
  requirements.txt
  app/
    __init__.py
    main.py                    # API registration, SPA static fallback
    api.py                     # /api endpoints
    schemas.py                 # Pydantic request/response
    simulation/
      __init__.py
      models.py                # typed, immutable data models
      fixtures.py              # synthetic 8 facility dataset + scenarios
      generator.py             # seeded deterministic jobs
      latency.py               # synthetic latency function
      engine.py                # event/capacity scheduler core
      policies.py              # local-first and water-aware scoring
      accounting.py            # per-job and aggregated resource estimates
      compare.py               # fairness/matched-work metrics
  tests/
    test_accounting.py
    test_capacity.py
    test_schedulers.py
    test_reproducibility.py
    test_api.py
frontend/
  package.json
  package-lock.json
  tsconfig.json
  vite.config.ts
  src/
    main.tsx
    App.tsx
    api/client.ts
    types.ts
    components/
    styles/
  index.html
Dockerfile
render.yaml
README.md
```

Use pragmatic structure; rename with justification but update Docker and docs together. Dockerfile scaffold assumes `frontend/package-lock.json`, `frontend/dist`, `backend/requirements.txt`, and `backend/app/main.py`; preserve or explicitly change them consistently.

## Backend design

- Simulation logic is pure, typed and testable without HTTP or rendering libraries.
- Pydantic validates inbound API; internally use immutable dataclasses or validated equivalents to prevent one scheduler mutating inputs reused by the other.
- One comparison request generates one immutable scenario and runs both policies independently.
- Avoid pandas/SciPy/PyTorch or unbounded worker pools for v1. Standard Python structures (`heapq`, `random`, `math`, `dataclasses`) suffice.
- Track runtime with simple timing; avoid promising specific response time on 0.1 CPU Render before measuring.
- Return policy outputs, summaries, samples of individual explanations and aggregate facility allocation; cap returned per-job records if needed. Include complete dataset in download export only if reasonable under payload limits.
- Consider an HTTP request body size cap, global maximum job count 2,000, and one bounded simulation per request. Enforce size and timeout safeguards without relying only on frontend controls.

## Stage 05 frontend implementation

`api/types.ts` only aliases the generated `api/schema.d.ts`; wire types are not
maintained separately. `api/validate.ts` uses Ajv 2020 with the committed backend
OpenAPI schemas and strict finite numbers, followed by ID/parity cross-checks.
It performs no scientific accounting or scheduler ranking. `configuration.ts`
validates draft inputs against server metadata. App state retains the displayed
run separately from draft settings and failed-request retry parameters.

`Comparison`, `Charts`, `FacilityDiagram`, `DecisionInspector` and `Methodology`
project server fields into accessible HTML/CSS. Bars have tabular alternatives;
job views render ten rows per page, not thousands of DOM rows. `export.ts` joins
complete input/outcome records without rerunning calculations. JSON is complete;
CSV is full precision with provenance, parameters, units and scientific basis.
No CDN, tiles, web fonts, chart library, runtime external API or persistence.

Docker copies the OpenAPI snapshot and saved test example into the build stage
because TypeScript checks the response validators and test imports. They and all
Node/test tooling are excluded from the Python runtime stage; only compiled
assets are copied. Native frontend lint tooling is development-only. No new
service, backend equation, scheduler or endpoint is introduced.

## API and frontend interaction

See `docs/API_SPEC.md` for exact routes and response shape. Typed client maps Pydantic response to TypeScript. Prefer one `/api/compare` request for fairness and simplicity, rather than calling each scheduler with potentially different generated jobs. Export data from actual response, including schema/version and assumptions. Show a useful error message on 422, 429 and 500.

## Static serving

Mounted compiled assets are immutable at runtime. `GET /` serves `index.html`; `/assets/*` serves built JS/CSS. Unknown non-API frontend paths may fall back to `index.html` but unknown `/api/*` must yield JSON 404, never SPA HTML.

## Packaging and local run

Backend local:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Frontend local (separate terminal):

```bash
cd frontend
npm ci
npm run dev
```

CI (Codex creates in stage 07 after code exists) runs Python tests, frontend type-check/build, Docker build, and minimal smoke. `Dockerfile` uses compiled frontend in production.

## Security/performance decisions

Stateless simulation with no login or storage; exports generated client-side or returned as downloadable payload. Avoid third-party pixels and tracking. Rate limits, request caps and safe exception handling should be proportionate to the free instance. Avoid server filesystem writes for user data. Logs must not include secrets. Do not use a production dynamic frontend server, multi-container orchestrator or hosted database unless a later iteration justifies it.
