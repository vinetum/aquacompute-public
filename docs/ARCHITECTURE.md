# System architecture

AquaCompute packages a React and TypeScript dashboard and a FastAPI service in one Docker image. The browser holds the most recent successful result. The server keeps no user accounts, experiment store or durable queue.

## Request path

```text
Browser ── GET /api/health and /api/metadata ──► controls and limits
   │
   └── POST /api/compare
         ├── body limits, strict schema validation and admission
         ├── one immutable scenario (jobs, facilities, assumptions)
         │     ├── local-first ledger
         │     ├── water-aware ledger
         │     └── optional multi-objective ledger
         └── accounting, parity checks and bounded serialization
                       │
                       ▼
            validated response in the browser
            charts · facility and job inspection · JSON/CSV
```

| Responsibility | Implementation |
| --- | --- |
| Health, static assets and SPA routing | [main.py](../backend/app/main.py) and [configuration](../backend/app/config.py) |
| Input validation and error handling | [API](../backend/app/api.py), [schemas](../backend/app/schemas.py), [limits](../backend/app/limits.py) and [errors](../backend/app/errors.py) |
| Request to simulation translation | [service.py](../backend/app/service.py) |
| Frozen inputs | [models](../backend/app/simulation/models.py), [generator](../backend/app/simulation/generator.py) and [facilities](../backend/app/simulation/fixtures.py) |
| Resource reservations and scoring | [engine](../backend/app/simulation/engine.py), [latency](../backend/app/simulation/latency.py) and [policies](../backend/app/simulation/policies.py) |
| Physical quantities and comparison | [accounting](../backend/app/simulation/accounting.py) and [comparison](../backend/app/simulation/compare.py) |
| Presentation | [client](../frontend/src/api/), [dashboard](../frontend/src/App.tsx), [components](../frontend/src/components/) and [downloads](../frontend/src/export.ts) |

## Isolation and reproducibility

A local seeded generator constructs the jobs once. Each policy processes the same frozen inputs with separate mutable reservations. A completion releases slots before the next job at the same timestamp. A placement changes a policy’s future options, so equal inputs do not guarantee equal completed work.

The backend computes physical quantities, reconciles totals and compares completed IDs. The scenario hash identifies the input snapshot. Experiment identity also includes the selected policies and normalized weights. Timing is observational. See the [scientific model](MODEL_SPEC.md) and [decision record](DECISIONS.md).

The browser uses generated TypeScript declarations and validates JSON against the same [OpenAPI snapshot](openapi.json) with Ajv. It checks run identity and consistency before replacing a valid result. Editing the draft or failing a request cannot relabel previous downloads. JSON retains full input and outcome records. CSV joins outcomes to jobs locally.

## Resource and failure boundaries

- The server limits streamed bodies to 16 KiB and applies a five-second receive deadline. It validates inputs before starting the comparison.
- A process-wide permit admits one comparison. A worker thread keeps the async health route responsive. The permit remains held until work finishes, even if the caller disconnects. Contention returns 429 with retry guidance.
- The ten-second compute budget is cooperative. The API limits detailed traces to 50 per policy, retains every job outcome and rejects responses larger than 4 MiB. See [error semantics](API_SPEC.md#http-errors).
- The browser bounds bootstrap and comparison waits at 20 and 30 seconds respectively. It can retry explicitly. [Browser tests](../frontend/tests/) exercise canceled, unavailable and contradictory responses using isolated test inputs.

## Build and deployment

Vite builds static assets with Node in a separate stage. A pinned installer builds the Python dependency tree from hash-locked binary wheels. The digest-pinned Wolfi/glibc runtime contains the app, Python dependencies and compiled assets. It runs as UID/GID 10001. No Node process, compiler, external API or writable data volume is required.

The [Dockerfile](../Dockerfile) starts one Uvicorn worker on `0.0.0.0` and reads `PORT` (default 10000). Running more workers would multiply the process-local admission limit. Lifecycle and error logs remain enabled with access logging disabled. FastAPI serves same-origin assets and an HTML fallback for client routes. Unknown API and asset paths remain JSON errors.

For development, Vite on port 5173 proxies API requests to port 8000. The [example environment](../.env.example) documents shell settings. The application does not automatically read a dotenv file. Production requires built assets. The [Render Blueprint](../render.yaml) selects one Free Docker service with manual deployments and health checks at `/api/health`. See the [operations guide](RENDER_GUIDE.md) and [container verification](verification/RENDER_READINESS.md).
