# AquaCompute

[Live demo](https://aquacompute-demo.onrender.com/) · [Scientific model](docs/MODEL_SPEC.md) · [Architecture](docs/ARCHITECTURE.md) · [API](docs/API_SPEC.md) · [Verification](docs/verification/README.md)

A data center that needs little water for cooling may still draw electricity from a water-intensive grid. **AquaCompute** simulates how routing AI workloads across eight fictional US facilities changes water consumption, electricity use, carbon emissions, cost and network latency.

Each policy starts with the same jobs and facilities. Its decisions change which slots remain available for later arrivals. The dashboard checks **which jobs finished** before reporting an overall water difference. All environmental values are synthetic estimates.

![AquaCompute comparing three policies. Different jobs completed, so the dashboard withholds overall savings and shows the direct and grid-related water totals separately.](docs/dashboard.png)

*Local Dispatch Blue dashboard at [d0deea7](https://github.com/vinetum/aquacompute-public/commit/d0deea7bf6ac119a0e14fa204d3448959eb01ede). The [verified Render run](docs/verification/RELEASE_REPORT.md#live-render-verification) used an earlier revision, `6f34377`, on December 22, 2026. The Free service may need about a minute to wake after inactivity.*

## Reproduce the comparison

1. Open the [demo](https://aquacompute-demo.onrender.com/). Keep **Typical**, **300 jobs** and **seed 42**. Enable **Multi-objective**, leave all four weights at 1 and select **Run comparison**.
2. Compare completed jobs before reading the water totals. In the [recorded run](docs/verification/RELEASE_REPORT.md#interpreting-the-live-result), local-first completed 284 jobs and water-aware completed 285. Only 276 were common to both. A comparison on that subset cannot establish savings for the whole workload.
3. Select a job to inspect its candidate facilities, placement and rejection reasons. Export JSON for the complete response or CSV for one row per job and policy.
4. Replay with the same settings. Scientific outputs should match apart from execution timing. Then switch to **Heatwave** to change facility assumptions while holding the workload fixed.

## How scheduling works

The Python engine processes jobs in arrival order. Each policy has its own capacity ledger and immediately accepts or rejects each job. A site must meet eligibility, slot, latency and deadline constraints.

| Policy | Choice among feasible sites |
| --- | --- |
| Local-first | Lowest modeled network latency |
| Water-aware | Lowest combined on-site and electricity-related water consumption |
| Multi-objective | Lowest weighted score across normalized water, carbon, electricity cost and latency |

These are deterministic, online greedy heuristics. An early assignment can displace a later job. Water-aware scheduling can increase total consumption even when the same jobs finish.

For an accepted job, facility electricity equals IT kWh × PUE. Direct water equals IT kWh × site WUE. Grid water, operational carbon and electricity cost each use **facility kWh** multiplied by the corresponding regional intensity or price. Rejections add no consumption. The [model](docs/MODEL_SPEC.md) gives units, distributions, tie-breaks and worked examples.

The model uses constant synthetic intensities, homogeneous slots and no queue. It excludes embodied impacts, idle loads and network energy. The results cannot establish measured water savings or a globally optimal schedule.

## Run locally

With Git and Docker BuildKit, run the following commands.

```bash
git clone https://github.com/vinetum/aquacompute-public.git
cd aquacompute-public
docker build -t aquacompute:local .
docker run --rm -p 127.0.0.1:10000:10000 aquacompute:local
```

Open [the dashboard](http://127.0.0.1:10000) or [interactive API docs](http://127.0.0.1:10000/api/docs). The build downloads dependencies. Simulation needs no credentials, external datasets or database.

```bash
curl -fsS http://127.0.0.1:10000/api/health
curl -fsS http://127.0.0.1:10000/api/metadata
curl -fsS -H 'Content-Type: application/json' --data-binary @docs/examples/compare-request.json \
  http://127.0.0.1:10000/api/compare
```

The [example request](docs/examples/compare-request.json) runs 50 jobs. Compare its output with the [recorded response](docs/examples/compare-response.json), ignoring `timing`.

## Develop and test

Use Python 3.12+, Node.js 22.12+, npm and Make. From the repository root, run `make setup`, then `make dev-backend` and `make dev-frontend` in separate terminals. Open [Vite](http://127.0.0.1:5173). It proxies `/api` to FastAPI on port 8000.

```bash
make lint-backend test
make lint-frontend test-frontend typecheck build
.venv/bin/python scripts/export_openapi.py --check
(cd frontend && npx playwright install --with-deps chromium)
make test-browser test-integration
```

Run `make serve` after building to serve the compiled dashboard and API together on port 10000. See [verification](docs/verification/README.md) for cross-browser tests, schema regeneration, Docker probes and the [31 acceptance criteria](docs/TEST_PLAN.md).

## Engineering guide

| Area | Entry points |
| --- | --- |
| Simulation | [Workloads, constraints, policies and accounting](backend/app/simulation/) · [Scientific sources](docs/SOURCES.md) |
| API | [FastAPI and Pydantic](backend/app/) · [OpenAPI](docs/openapi.json) · [Limits and errors](docs/API_SPEC.md#resource-limits-and-safe-execution) |
| Dashboard | [React, TypeScript and Vite](frontend/src/) · [Using the dashboard](docs/PRODUCT_SPEC.md) · [Accessibility and exports](docs/UX_SPEC.md) |
| Design | [System architecture](docs/ARCHITECTURE.md) · [Decision record](docs/DECISIONS.md) · [Research directions](docs/ROADMAP.md) |
| Operations | [GitHub Actions](.github/workflows/ci.yml) · [Dockerfile](Dockerfile) · [Render guide](docs/RENDER_GUIDE.md) |

One non-root Uvicorn process serves the frontend and API. The service admits one comparison at a time, up to 2,000 jobs. Busy requests receive HTTP 429. Experiments are not stored on the server. Save exports before leaving the page.

## License

[MIT](LICENSE) © 2026 vinetum for original code and documentation. Keep the copyright and permission notice when redistributing. Dependencies and [IBM Plex fonts](frontend/public/fonts/) retain their [third-party terms](docs/PUBLICATION.md#third-party-terms).
