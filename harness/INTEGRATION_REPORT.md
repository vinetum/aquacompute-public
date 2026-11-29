# Stage 06 integration evidence

Observed 2026-11-17 (America/Chicago). Local integration evidence only; no public
or Render deployment, production benchmark or real-world water savings claim.

## Source, scope and contract decisions

- Started from clean Stage 05 branch at `8a220c00111420c9791100ff5ba8a92311d77bf2`.
  GitHub confirmed PR #6 merged into latest main
  `9990b660a1fb38fa3440d5bd67f0f1e37d9b3967`. Its tree exactly matched the local
  UX work. Imported/verified the actual signed merge object, advanced main only
  as a descendant, then created `stage06-integration`. Existing refs/history and
  files were preserved. The delivery PR targets main.
- Read AGENTS, GOALS, PLANS, PRODUCT_SPEC, MODEL_SPEC, TEST_PLAN, API_SPEC,
  UX_SPEC, STATUS, IMPLEMENTATION_PLAN and the entire Stage 06 prompt.
- No unresolved specification conflict. The documented API accepts four preset
  IDs, not arbitrary user-supplied jobs/facilities. Counterexamples therefore use
  a separate test-only server that injects invented inputs into the **unchanged**
  engine and endpoint. These reserved test seeds/failure hooks do not exist in
  production. Production browser cases use the actual built Docker app.
- JSON is the full response archive with summaries, assumptions, units and
  bounded traces. The prompt explicitly permits CSV as one row/job/policy; that
  existing format is retained and documented. Exhaustive reconciliation proves
  resource summaries and both matched subsets from its rows. Unchosen facilities,
  full candidate traces and boundary prose require JSON.
- Stage 06 adds integration evidence and closes documentation/build gaps. CI,
  independent QA/security/scientific review, release and Render work remain
  later stages. No dashboard redesign or scientific/scheduler/API change.

## Findings and changes

1. README still called Stage 06 uninvoked and its bottom deployment section still
   described a Stage 01 foundation. Replaced stale current-state claims; added
   actual architecture, six dimensional equations, synthetic distributions,
   policy definitions, fairness caveats, export columns, commands and demo.
2. Comprehensive cross-layer/export/replay tests were absent. Added four HTTP
   orchestration tests, fifteen browser integration journeys and a bounded live
   HTTP/accounting/resource verifier. Existing Stage 02–05 tests/assertions remain.
   Browser test sources now participate in TypeScript checks, and both runners
   can target an external production container without replacing their assertions.
3. The rootless VFS builder exhausted the shared 7.9 GiB workspace during initial
   builds. Reclaimed disposable build cache and obsolete local foundation/API
   image tags; Stage 05 image was retained and also saved outside Git. Source,
   specifications and Git history were untouched. Set Docker's final workdir
   before copying/installing files, removing a redundant full-filesystem snapshot
   with the same `/app/backend` runtime paths. Final build succeeded.
4. Initial new browser harness attempts exceeded their budget because every
   numeric cell generated a trace step; another Reset locator matched both
   visible help and a screen-reader announcement. Kept exhaustive checks, used
   Node assertions inside row loops, and selected the exact visible help text.
   The disk-full run was discarded and all affected checks rerun successfully.

No defect requiring a production engine/API/dashboard/export behavior change was
found. A Git diff against the base confirms `backend/app`, `frontend/src`, API
snapshot, dependency locks and prior test assertions are unchanged.

## Executed workflows and scientific checks

- Default Typical / 300 / seed 42, then seed 43, restored seed and all three
  policies with raw weights 2/1/0/3; repeated scientific response equality excludes
  only the explicitly observational `timing` object. Hashes, outcomes and
  deterministic explanations match; draft edits do not relabel exports.
- All four presets at fixed seed retain identical jobs and alter real facility
  assumptions. Heatwave PUE +0.15 / WUE ×1.25 checked explicitly. Each HTTP request
  generates one frozen scenario and three distinct execution engines, with new
  engines on replay and no before/after canonical-input mutation.
- Completed policy metrics, facility detail, job search/trace, methodology,
  chart-table alternatives, Reset and real JSON/CSV browser downloads. Every
  job/policy/resource/assignment row and each policy/matched resource sum audited,
  including 6,000 CSV rows at 2,000 jobs / three policies. Ten job rows are rendered
  per page; preview cap 50 never drops complete exported outcomes.
- Independent dimensional audit checks direct = IT kWh × WUE, facility = IT kWh ×
  PUE, indirect = facility kWh × grid intensity, carbon/cost = facility kWh × their
  constants, totals and zero rejected resources. Interval sweep checks capacity,
  valid completion/deadline/latency and eligibility.
- Strict completed-ID parity, including equal counts with different IDs; suppress
  unqualified overall change on nonparity. Both sides of shared-job sums checked.
  Actual engine counterexamples cover higher water, zero difference, unequal
  completion, zero water and all infeasible jobs. Conditional subset caveats and
  safe blank/undefined percentages survive UI and downloads. No heuristic win is
  assumed or selected as a benchmark.
- Invalid controls issue no POST; invalid HTTP count/seed/preset/policy/weights,
  literal NaN and oversized body produce documented 4xx. Offline bootstrap/run,
  preserved previous results, recovery, controlled real HTTP 500 with safe error
  text, loading/disabled duplicate submission and recovery all tested. Waiting
  tests delay a genuine endpoint response rather than inventing results.
- Desktop 1440, tablet 834 and mobile 390 px complete journeys plus original
  320 px coverage, keyboard selection/Enter submission/table scrolling, reduced
  motion, no document overflow, chart text alternatives and axe WCAG A/AA checks.
  Actual screenshots visually reviewed; automated checks do not establish full
  accessibility conformance or replace manual assistive-technology testing.

## Commands and results

| Command (repository root) | Actual result |
| --- | --- |
| `make test` | 251 passed in 10.41 s; one existing Starlette/httpx deprecation warning |
| `npm --prefix frontend test` | 53 passed, 4 files, 18.43 s |
| `npm --prefix frontend run lint` | PASS, no diagnostics |
| `npm --prefix frontend run typecheck` | PASS, includes browser/integration sources |
| `npm --prefix frontend run build` | PASS; 118 modules; JS 428.97 kB / 125.52 kB gzip, CSS 25.81 / 6.75 kB, HTML 0.58 kB |
| `.venv/bin/python scripts/export_openapi.py --check` | PASS, application and documented schema identical |
| `make api-contract && git diff --exit-code -- docs/openapi.json frontend/src/api/schema.d.ts` | PASS; regenerated OpenAPI / pinned openapi-typescript 7.13.0 declarations unchanged |
| `uvx ruff check --isolated --select E4,E7,E9,F backend frontend/tests/support scripts` | PASS; no separate Python static type-checker configured |
| `frontend/node_modules/.bin/oxlint --config frontend/.oxlintrc.json frontend/tests/e2e frontend/playwright.integration.config.ts` | PASS, integration sources/config |
| `PLAYWRIGHT_CHROMIUM_EXECUTABLE=/usr/bin/chromium npm --prefix frontend run test:integration` | Initial host suite: 14 passed in 1.0 min before the extra loading test |
| `AQUACOMPUTE_TEST_URL=http://127.0.0.1:10001 PLAYWRIGHT_CHROMIUM_EXECUTABLE=/usr/bin/chromium npm --prefix frontend run test:integration` | Final suite: 15 passed in 1.0 min; ordinary cases use Docker, six counterexamples and controlled failure use isolated real-engine test API |
| `AQUACOMPUTE_TEST_URL=http://127.0.0.1:10001 PLAYWRIGHT_CHROMIUM_EXECUTABLE=/usr/bin/chromium npm --prefix frontend run test:browser` | 6 passed in 37.6 s against production Docker |
| `docker build --secret id=proxy_ca,src=/etc/ssl/certs/ca-certificates.crt -t aquacompute:stage06-integration .` | PASS after environment cleanup; dependency install and TypeScript/Vite build executed |
| `docker run -d --name aquacompute-integration --read-only -p 127.0.0.1:10001:10001 -e PORT=10001 aquacompute:stage06-integration` | PASS; UID 10001, production settings, one Uvicorn worker, final workdir `/app/backend` |
| `.venv/bin/python scripts/smoke_foundation.py --base-url http://127.0.0.1:10001` | PASS; health, HTML, 2 compiled assets, JSON missing-API/asset 404s |
| `.venv/bin/python scripts/verify_integration.py --base-url http://127.0.0.1:10001 --container aquacompute-integration --samples 3 --verify-restart --output harness/INTEGRATION_METRICS.json` | 36/36 measured HTTP comparisons passed replay/contract/accounting/constraint audits; restart replay, concurrent 200/429 and health passed |
| `git diff --check` | PASS |

Docker image: `sha256:b67af34055673eeb3793e92bd121daa40544783b47da702ddf3413e51e2c7772`,
136,554,877 bytes (Docker-reported image size). Optional managed-proxy CA was
mounted only for install, not embedded. Dockerfile and required source/asset
paths were exercised, not inferred from an older image.

## Local resource and lifecycle observations

Raw samples, request parameters, image identity, limits and lifecycle observations
are in [INTEGRATION_METRICS.json](INTEGRATION_METRICS.json). Four presets ×
50/300/2,000 jobs × three sequential requests = **36** successful comparisons;
all three policies and the maximum 50 decision previews were requested.
The service was restarted before this matrix; initial RSS was 50.95 MiB.
Elapsed time includes HTTP and complete response reading, excluding the
client-side scientific audit. No other browser suite/build ran during samples.

| Jobs | Preset | Median HTTP ms (3 samples) | Maximum wire bytes | RSS after (MiB) | Cumulative HWM (MiB) |
| --- | --- | ---: | ---: | ---: | ---: |
| 50 | typical | 46.58 | 600,060 | 56.61 | 56.61 |
| 50 | heatwave | 51.19 | 600,088 | 56.99 | 56.99 |
| 50 | scarcity | 48.07 | 600,043 | 57.13 | 57.13 |
| 50 | capacity | 49.23 | 578,690 | 57.16 | 57.16 |
| 300 | typical | 211.27 | 1,043,390 | 62.50 | 63.19 |
| 300 | heatwave | 218.48 | 1,039,901 | 63.52 | 63.52 |
| 300 | scarcity | 186.49 | 1,043,952 | 63.98 | 63.98 |
| 300 | capacity | 211.98 | 973,076 | 63.98 | 63.98 |
| 2,000 | typical | 1123.56 | 3,578,274 | 86.08 | 99.04 |
| 2,000 | heatwave | 1122.79 | 3,581,537 | 95.65 | 99.34 |
| 2,000 | scarcity | 1142.91 | 3,593,022 | 97.67 | 99.43 |
| 2,000 | capacity | 1040.68 | 3,416,392 | 97.09 | 99.43 |

**Memory meaning:** kernel `/proc/1/status` snapshots of the Uvicorn process.
VmHWM is the cumulative resident-memory high-water mark since startup, not
per-request allocation, sampled CPU usage, total container memory or an enforced
limit. Peak observed HWM was 99.43 MiB. The largest wire response was 3,593,022
bytes, below the 4,194,304-byte API cap. Individual measured HTTP samples ranged
45.16–121.20 ms (50 jobs), 169.00–296.03 ms (300), and 994.98–1,197.05 ms (2,000).
These short local observations cannot predict Render CPU credits or cold starts.

A separate actual maximum-capacity browser run is recorded in
[INTEGRATION_BROWSER_OBSERVATION.json](INTEGRATION_BROWSER_OBSERVATION.json):
2,174.48 ms action-to-ready including automation, 9,022,968 bytes used /
45,420,544 bytes allocated JS heap in one post-download snapshot (neither browser
RSS nor peak). Pretty JSON export was 4,968,887 bytes and CSV 6,342,797 bytes.
Downloads can exceed the compact HTTP cap because JSON is indented and CSV
repeats row metadata; they remain bounded by job/policy counts. All 6,000 CSV
rows reconciled. This focused browser observation passed in 8.42 s total;
the total test duration is not the action-to-ready measurement. Exact command
and image identity are stored alongside the observed values.

The verifier also executed `docker restart aquacompute-integration`, waited
for health (local restart-to-health 1,649.38 ms), then compared the full scientific
response before/after, excluding timing: identical. Simultaneous 2,000-job
requests returned one 200 (1,014.96 ms), one 429 (5.47 ms), and health 200
(3.93 ms). This demonstrates one overlapping admission observation and replay,
not sustained throughput or a Render cold start. `/experiment/replay` served
the real SPA; live `/api/openapi.json` exactly matched the checked-in contract.

Limits observed in metadata: 16,384 request bytes; 4,194,304 response bytes;
50–2,000 jobs; seed 0–4,294,967,295; 0–50 decisions/policy; one active task;
5-second body receive and 10-second cooperative compute budget. Render was not
contacted. Docker reported `memory_limit=0`, `nano_cpus=0`, VFS, no cgroup driver.

## Remaining limits and gate

- Render/public deployment, current Blueprint/Free terms, sleep/cold starts and
  actual constrained-instance fitness: **NOT_VERIFIED**. Rootless local Docker
  uses VFS and reports no cgroup driver; CPU/RAM ceilings were **not enforced**.
  Read-only filesystem/non-root/one-worker operation was tested, not a Render VM.
- Time budget is cooperative, admission is one task per process and busy callers
  receive 429 rather than queueing. Maximum result/trace/body sizes remain bounded.
  Host disk exhaustion was a build-environment limitation, not a simulated
  out-of-memory or production load test. Major base-image tags remain mutable.
- Model estimates remain synthetic, constant-intensity and simplified; no queue,
  idle/network/embodied impacts or calibrated real facilities. Selected shared-job
  subsets can be biased; heuristic outcomes need not be improvements.
- Physical mobile-device memory/performance, full manual screen-reader,
  Safari/Firefox, load/soak, independent security and
  scientific review remain later gates. No new dependencies or runtime services.

Stage 06 gate: **PASS** for checkpoints A–D and the requested local integration
criteria. No open high/critical integration defects. This is not a release or
Render-readiness decision.
Exact next stage after a passing gate: `prompts/07_VERIFICATION.md` (not executed).
