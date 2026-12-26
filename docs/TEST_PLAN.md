# Verification matrix and acceptance evidence

The 31 checks below define the release criteria. Record the exact revision, environment, commands and observed results for each run. See the [test commands](verification/README.md) and the [release evidence](verification/RELEASE_REPORT.md#evidence-by-acceptance-criterion).

| ID | Verification | Suggested evidence |
| --- | --- | --- |
| SCI-01 | Hand-derived WUE/PUE/grid water/carbon/cost arithmetic | `pytest` case with known inputs |
| SCI-02 | Two policies receive identical seed, jobs, scenario | frozen data fixture hash / equality test |
| SCI-03 | Same seed reproducible; deterministic tie-break | repeat comparison test |
| SCI-04 | Capacity never exceeded in overlapping intervals | event audit with small counterexample |
| SCI-05 | Eligibility, deadline and latency constraints never broken | boundary fixtures and rejection reasons |
| SCI-06 | Rejected jobs contribute no resource consumption | conservation tests |
| SCI-07 | Job totals equal per-facility/overall aggregates | reconciliation assertions |
| SCI-08 | Nonparity suppresses unqualified savings headline | API plus UI test |
| SCI-09 | Identical intensities do not invent benefit | control scenario |
| SCI-10 | Water-aware heuristic picks minimum per-arrival feasible estimated liters | independent oracle on small fixture |
| API-01 | Health/metadata/compare return valid JSON | FastAPI tests |
| API-02 | Wrong inputs, NaN/infinity, excessive size, wrong types get 4xx | tests |
| API-03 | Unknown API route remains JSON 404 | tests |
| API-04 | Repeated comparisons equivalent aside from timing | JSON equality canonicalization |
| API-05 | Streamed input, full-outcome output and trace budgets enforced | test_limits.py/test_api_compare.py maximum/oversize cases |
| API-06 | One compute task, responsive health, cancellation-safe permit cleanup | test_limits.py concurrent/cancel/failure/deadline cases |
| API-07 | Generated OpenAPI/TypeScript contract and actual example validate | scripts/export_openapi.py --check, schema/example test, TS build |
| WEB-01 | `npm run build` and TypeScript type-check pass | command output |
| WEB-02 | Controls run API comparison, not mocked charts | browser/manual smoke or UI test |
| WEB-03 | Error, loading, empty, nonparity and negative difference states correct | UI tests/manual screenshots |
| WEB-04 | CSV/JSON exports reflect selected real run and include provenance | export tests |
| WEB-05 | Responsive keyboard navigation, form labels and chart text alternatives | axe/manual checks |
| INF-01 | `docker build` completes with pinned install | command output |
| INF-02 | `docker run` serves `/`, assets and `/api/health` | curl/HTTP smoke |
| INF-03 | Container respects injected `PORT` and binds `0.0.0.0` | smoke |
| INF-04 | Built production app can run real comparison on local container | HTTP request/metrics |
| INF-05 | `render.yaml` config checked against current Render Blueprint schema | validation where available |
| OPS-01 | No embedded secrets, unsafe debug modes, dependence on local DB | code review |
| OPS-02 | Default workload not prohibitively slow / memory-heavy for target | measured test and cap |
| DOC-01 | README + methodology + limits + run instructions correspond to implementation | documented review |
| REL-01 | Live public URL loads and executes comparison | only if URL was provided and really tested |

## Minimal manual smoke

Run server, visit in an incognito browser, choose 300 jobs/seed 42/Typical, run, inspect two policy outputs, inspect one job, export JSON/CSV, rerun same seed and check scientific totals unchanged, change seed and observe inputs differ, choose heatwave, verify actual assumption changes, turn off network in devtools to test error state, inspect mobile layout. Mark `NOT_VERIFIED` when browser automation unavailable.

## Red-team scenario checks

- If optimizer serves fewer jobs, raw total liters may be smaller; verify no misleading marketing message.
- Sites with WUE zero can still incur indirect water via electricity; check accounting.
- Facility with higher PUE should increase both facility-energy and indirect water and carbon for fixed IT kWh.
- Site with lower direct water may have higher total water due to grid intensity; optimizer must use defined objective.
- No feasible candidate: correct rejected status and reason, no water consumption.
- If all sites have equal intensities, avoid reporting positive liters saved when allocations merely shift locations.
- Negative savings: show as a worse outcome, not clamp to zero.
- Avoid arbitrary hidden filtering that drops difficult jobs from one policy.
- Direct and indirect are different boundary categories, not synonymous with withdrawal/consumption.

## Gate semantics

**PASS**: tests executed, expected invariant proven, no severity-1 or severity-2 blocker, known limitations clearly noted. **FAIL**: check executed and failed or major design issue identified. **NOT_VERIFIED**: could not execute required check due to environment limits. Never silently turn NOT_VERIFIED into PASS.
