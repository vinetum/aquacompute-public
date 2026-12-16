# Version 1 API contract

Use same-origin `/api`. Keep all routes under `/api` and expose OpenAPI via FastAPI; avoid user-controlled code injection and arbitrary resource creation. Exact JSON fields may be adjusted during implementation if schema tests/TypeScript types/docs are updated together.

## `GET /api/health`

Stage 04 implements health, metadata and comparison. Health returns
`status="ok"`, `service="aquacompute"`, `model_version="v1"`, `stage="api"`,
`simulation_available=true`. This means API availability, not a deployed dashboard
or measured operational health. It performs no simulation and remains responsive
while a comparison worker is active. The previous Stage 01 not-implemented fields
are superseded; the existing shell health client/types are aligned.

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

Every actual field must use computed results and typed schemas. The conceptual
parity/count placeholders above are populated in real responses. Null is correct
for mathematically undefined or parity-suppressed percentages, and for an
unrequested optional policy; these cases have documented basis/warnings.
Rejected assignments and reasons are explicit. Actual full schemas are in
[openapi.json](openapi.json), generated from the running application model.

## Stage 04 request schema and contract decisions

The documented endpoint is a **comparison** with mandatory baseline and
water-aware results. The additional request to validate algorithm choices does
not replace this with a single-policy route. `algorithms` therefore selects the
required pair, optionally extended by Stage 03's multi-objective policy. Requests
omitting either required policy are 422. No arbitrary jobs/facilities, code,
URLs, resource-budget overrides or extra fields are accepted.

| Field | Default | Validation |
| --- | --- | --- |
| seed | 42 | strict integer 0..4,294,967,295; no bool/string/float coercion |
| job_count | 300 | strict integer 50..2,000, also <= server cap; implicit default lowers to an operator-lowered cap |
| scenario | typical | typical, heatwave, scarcity, capacity only |
| algorithms | [local_first, water_aware] | unique list of 2..3 allowlisted names including both required policies; output order is always canonical |
| objective_weights | null | only with multi_objective; strict object water/carbon/cost/latency, finite nonnegative numeric values, at least one positive; missing axes use library defaults 1 |
| decision_limit | 10 | strict integer 0..50 detailed decisions per policy; does not truncate job outcomes |

Metadata publishes limits/defaults, labels, algorithm objectives, objective order,
default raw/normalized weights, units, versions and synthetic model boundary.
Extreme positive weight ratios may round a normalized component to zero in
binary64; accepted finite input is not an exact-arithmetic preference guarantee.
Inspect the returned normalized weights and prefer comparable input magnitudes
(see MODEL_SPEC section 10 and the Stage 08 numerical counterexample).
No request range or API schema is changed by this disclosure.

`objective_weights` never changes accounting. Library normalization/ranking is
unchanged; MODEL_SPEC section 10 remains authoritative. A dimensionless score
is never returned as liters or as measured water savings.

Example with all three policies (also supported by the dashboard controls):

```json
{"seed":42,"job_count":300,"scenario":"capacity","algorithms":["local_first","water_aware","multi_objective"],"objective_weights":{"water":1,"carbon":1,"cost":1,"latency":1},"decision_limit":10}
```

## Stage 04 concrete response and export representation

The baseline/water_aware/comparison keys above remain. Additions include
schema_version, scenario_hash, experiment_hash, policy_version, canonical
algorithms, complete job inputs, fictional facility inputs, and export guidance.
`parameters` echoes the validated canonical request, including raw objective
weights (not just normalized weights), for exact replay without round-trip
renormalization drift. It can be posted directly back to /api/compare.
`multi_objective` / `multi_objective_comparison` contain results when selected,
otherwise null. All selected policies share the same scenario_hash and immutable
input snapshot, with independent CapacityEngine execution state.

- Each policy has `summary`, `by_facility`, complete `outcomes` keyed by job_id,
  and a bounded `decisions` preview. The job inputs are stored **once** in top-level
  `jobs`, not repeated inside each policy row. `decisions_available`,
  `decisions_returned`, `decisions_truncated` disclose the deterministic preview.
- Summary includes generated/accepted/rejected/completed counts, acceptance,
  deadline counts/conditional compliance/generated-work service rate,
  `it_energy_served_kwh`, ResourceUsage values, water per served IT kWh and
  mean/p95/max latency. All values delegate to the scientific library.
- Resources contain it_energy_kwh, facility_energy_kwh, direct_water_l,
  indirect_water_l, total_water_l, carbon_kg_co2e and electricity_cost_usd.
  Empty means/zero-denominator ratios are null. An all-rejected valid simulation
  is HTTP 200 with zero resources, explicit rejections and comparison warnings.
- Comparison includes strict completed-ID parity, shared IDs/count, full
  `matched_job_totals.baseline/candidate` resources, water_difference_l and
  headline_total_water_change_pct. Both overall change values are null for
  unequal completed-ID sets even when counts match. Shared-job changes are
  explicitly labeled `shared completed jobs only` with selection-bias warnings.
  Negative/zero differences remain intact; undefined percentages are null.
- `assumptions` contains synthetic provenance and the exact versioned model
  assumptions. `units` labels all quantities. `timing.elapsed_ms` is measured
  local request compute/projection time, excluded from scientific replay checks;
  it is not a production benchmark. Scientific results, including preview order,
  are deterministic for identical requests. Experiment identity excludes preview
  size/timing but includes the selected algorithms and normalized weights.
- Export strategy: JSON retains all job inputs, all outcomes, units, versions,
  assumptions, parity and metadata. A later client can join jobs/outcomes on
  job_id for one CSV row/job/policy, retaining provenance and comparison basis.
  No export endpoint, stored experiment, background queue or regeneration is
  required. Detailed traces beyond the preview are deliberately excluded.

[examples/compare-request.json](examples/compare-request.json) and
[examples/compare-response.json](examples/compare-response.json) are a complete
request and **actual locally executed API response**, generated with seed 42,
50 jobs, typical and one decision preview per policy. The values are synthetic
model outputs, not measured savings. No conceptual placeholders are used there.

## Resource limits and safe execution

Defaults/hard ceilings: 16,384 request bytes, 2,000 jobs, 50 preview decisions per
policy, 4,194,304 response-body bytes, one active comparison with no admission
queue, 5 seconds to receive the body, and a 10-second cooperative compute budget.
An operator may lower ApiLimits in the app factory; clients cannot raise them.
Metadata reflects actual limits. JSON must be UTF-8 with unique keys and finite
numbers; unsupported media/encoding is rejected. Actual streamed body bytes are
checked before buffering beyond the cap, even without Content-Length.

Simulation/projection/validation/serialization run off the async health path.
The per-process permit remains held until the worker actually finishes, including
after HTTP caller cancellation. Busy comparisons return 429 with Retry-After: 1.
Compute time is checked before/after generation, between jobs and policy/report
phases, and after serialization. It is cooperative, not hard CPU preemption;
serialization/library single steps can pass a deadline before the next check.
Timed-out/oversized results are discarded, never partial success or silent
truncation of workload outcomes. These safeguards do not establish real Render
performance, uptime or throughput; those remain later deployment/load checks.

## HTTP errors

All error bodies use `{"error":{"code":"...","message":"...","details":[...]}}`;
details is optional and at most eight clipped field/message entries. Raw request
values and stack traces are not exposed. Errors from internal failures are logged
server-side; scientific infeasibility is represented in a successful result.

| HTTP | Meaning |
| --- | --- |
| 400 | Invalid/mismatched Content-Length |
| 408 | Body receive deadline exceeded |
| 413 | Declared or actual request body exceeds cap |
| 415 | Use application/json; compressed bodies unsupported |
| 422 | Invalid JSON/duplicate keys/nonfinite or invalid typed fields/choices/weights/counts |
| 429 | Comparison already active; Retry-After: 1 |
| 503 | Cooperative compute budget or response byte budget exceeded; lower job_count/decision_limit |
| 500 | Unexpected internal failure; sanitized message |
| 404/405 | Unknown API routes / unsupported methods on known routes; JSON, never SPA HTML |

OpenAPI is exposed at `/api/openapi.json`, docs at `/api/docs` (its OAuth redirect
also under /api). `make api-contract` writes docs/openapi.json and generates
frontend/src/api/schema.d.ts via pinned openapi-typescript 7.13.0. The health client
uses those generated types; no dashboard or comparison UI is added in Stage 04.
`python scripts/export_openapi.py --check` (using the project venv) and integration
tests detect schema drift. Frontend typechecking/build verifies the generated
declarations. Stage 02/03 scientific tests are retained unchanged.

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

## Stage 05 consumer (contract unchanged)

The dashboard calls health/metadata before enabling controls and sends a single
compare request for all selected policies. Required policies cannot be deselected;
optional multi-objective weights follow the documented request fields. The
browser uses generated aliases and validates incoming JSON against this same
OpenAPI snapshot. No scientific formula or percentage is calculated in the UI.
State is run-specific: exports and provenance refer to the last successful
response, while edited settings are clearly marked pending a new run.

Job outcomes are complete; only decision traces are previewed. The inspector
explicitly states when a selected job has no detailed candidate trace. JSON
preserves every response field; CSV uses one row/job/policy and unit-suffixed
columns, unrounded resource values, raw request/normalized weights, chosen
facility assumptions, provenance and parity basis. CSV is a flat outcome view,
not a replacement for the full JSON assumptions/candidate records. No additional
API endpoint or backend schema change is made by Stage 05.
