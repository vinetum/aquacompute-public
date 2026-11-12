# Version 1 API contract

Use same-origin `/api`. Keep all routes under `/api` and expose OpenAPI via FastAPI; avoid user-controlled code injection and arbitrary resource creation. Exact JSON fields may be adjusted during implementation if schema tests/TypeScript types/docs are updated together.

## `GET /api/health`

Stage 01 implements health only: `status="ok"`, `service="aquacompute"`,
`model_version="not_implemented"`, `stage="foundation"`,
`simulation_available=false`. A healthy web process does not mean a simulation
engine is present. The example below describes the eventual model API; metadata
and compare remain unimplemented and return JSON 404 until their stages.

Returns HTTP 200 e.g. `{ "status": "ok", "service": "aquacompute", "model_version": "v1" }`. Do not perform expensive simulations in health checks.

## `GET /api/metadata`

Return version, scenario labels, algorithms, allowed input ranges, synthetic-data disclaimer, and model boundary. This feeds UI controls without duplicated hardcoded values.

## `POST /api/compare`

Example request:

```json
{ "seed": 42, "job_count": 300, "scenario": "typical" }
```

Request size bounded. Same deterministic jobs/environment input for both policies. Example conceptual successful response structure, **not a computed result**:

```json
{
  "model_version": "v1",
  "scenario": "typical",
  "scenario_version": "synthetic-v1",
  "seed": 42,
  "job_count": 300,
  "synthetic": true,
  "source_disclaimer": "Illustrative assumptions, not measured facilities or real water savings",
  "units": {
    "direct_water": "L",
    "indirect_water": "L",
    "facility_energy": "kWh",
    "carbon": "kgCO2e",
    "latency": "ms"
  },
  "baseline": { "summary": {}, "by_facility": [], "decisions": [] },
  "water_aware": { "summary": {}, "by_facility": [], "decisions": [] },
  "comparison": {
    "service_parity": null,
    "shared_job_count": null,
    "matched_job_totals": {},
    "headline_total_water_change_pct": null,
    "warnings": []
  },
  "assumptions": {},
  "timing": {}
}
```

Codex must fill every **actual** field with computed results, define typed schemas, and avoid UI assumptions unsupported by the API. Example `null` placeholders indicate required future computation, never final acceptable response. Explicitly represent rejected assignments and reasons. Response should expose enough aggregated data and bounded sample decisions for visualization, with a documented export strategy.

## Errors

- 400 or 422: invalid or out-of-range scenario/seed/job count; structured error with safe human-readable message.
- 429: appropriate optional request throttling with retry guidance if implemented.
- 500: sanitized message and server-side exception logging, without leaking stack trace to client.
- Unknown `/api/route`: JSON 404.

## Deterministic API tests

- Same JSON request twice returns equivalent scientific payload (ignore server timing).
- Both policies have same generated `scenario_hash` / input IDs.
- Response totals reconcile with detailed assignments and matched-work metrics.
- Invalid inputs are rejected before expensive simulation.
- OpenAPI schema remains consistent with generated TypeScript interfaces or explicit hand-maintained matching tests.
