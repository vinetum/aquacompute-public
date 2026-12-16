# Stage 07 verification report

## Current Stage 07 gate: PASS — security remediation verified 2026-12-16

All thirteen original HIGH IDs are patched/replaced or their package families are
absent. The final local image and independently rebuilt hosted image both report
zero findings at every severity; hosted Trivy 0.77.0 used the newer Dec 16 19:08 DB.
Full backend suites pass on Python 3.12 and exact production Python 3.15 (333 each),
61 frontend and 24 browser checks pass, as do lint/types/build/contracts/Docker /
reliability and 48 exact scientific replays under enforced .5 CPU/512 MiB/no swap.
[Hosted run 49897173930](https://github.com/vinetum/aquacompute/actions/runs/49897173930)
passed both jobs. Observed process HWM rises 11.88% to 109.76 MiB; this measured
trade-off and the earlier CI registry failures are retained, not concealed.

See [SECURITY_REMEDIATION.md](SECURITY_REMEDIATION.md) for all thirteen individual
dispositions, versions, complete raw scans, commands/results and resource tables.
PR #8 remains draft, targeting main. Actual Render/deployment and later release
checks remain NOT_VERIFIED. Next exact prompt: `prompts/08_ADVERSARIAL_REVIEW.md`,
on explicit invocation; Stage 08 was not started. The initial report below is an
unchanged historical failure snapshot, superseded by this current evidence.

## Original Stage 07 audit — historical 2026-11-29 snapshot

Observed 2026-11-29 (America/Chicago).

**Stage 07 gate: FAIL — unresolved high-severity base-image advisory triage.**
Scientific, functional, local and hosted CI regression checks pass. This is not a release,
Render-readiness or deployment approval. No Stage 08 work was invoked.

## Source and audit scope

- Fresh environment had no checkout or local edits. Cloned the actual repository
  with full Git history; shell `git ls-remote` and GitHub independently resolved
  main to `f9f8082800346a39de1c1b8e1c169145dead737b`. PR #7 is merged and its
  `0899d46...` head is an ancestor. Created `stage07-verification` from updated
  origin/main. Existing source/specifications/prompts/tests/history are preserved.
- Read AGENTS, GOALS, PLANS, PRODUCT_SPEC, MODEL_SPEC, TEST_PLAN, the entire STATUS
  and implementation plan, API contract, Stage 06 report, complete Stage 07 prompt
  and actual engine/API/client/export/container/test code. Prior PASS statements
  were treated as claims requiring new evidence.
- Initial documentation conflicts: README said arrivals span 60 minutes and
  scarcity changes stress, but MODEL_SPEC, metadata and generator use [0,120]
  minutes and only a three-site WUE ×1.5 transform. Followed MODEL_SPEC and fixed
  README. API example's obsolete UI note and status's stale summary/handoff
  sections were reconciled without deleting dated evidence.
- No new algorithm, workload dataset, product feature or visual redesign. No
  formula, fixture, RNG, objective normalization, tie rule or scenario version
  changed. Added report-validation checks reject impossible manually constructed
  records; all valid measured scientific responses match Stage 06 exactly.

## Severity-ranked findings, reproduction and disposition

| ID | Severity | Finding and reproduction | Fix / evidence / status |
| --- | --- | --- | --- |
| QA-01 | Medium | `GET /%00`, `/assets/%00`, a 300-character path segment and a static symlink loop returned sanitized HTTP 500 | `main.py` treats filesystem representation/resolution errors as JSON 404; tests and actual container smoke pass; FIXED |
| QA-02 | Medium, conditional | With a mispackaged `index.html` symlink outside STATIC_DIR, a nested SPA request served the outside file. This requires control of the deployed asset tree; no public file-write capability was found | Apply the same containment rule to the SPA fallback; invented outside-file sentinel is denied; FIXED |
| QA-03 | Medium, internal validation | `aggregate_outcomes` accepted fabricated accepted rows that overbooked a site or invented zero latency at co-located sites. The actual schedulers/API did not produce those rows | Independently sweep half-open intervals and verify modeled geometry during aggregation/comparison verification; FIXED; valid results unchanged |
| QA-04 | Medium, client validation | Typed but contradictory echoed seed/size/preset, run version, trace count/disclosure or duplicate traces passed client validation | Fail closed on those cross-field contradictions; seven regression mutations plus genuine fixture preservation and actual browser failure/retry/download checks; FIXED |
| QA-05 | Medium documentation | README contradicted the actual arrival window and scarcity transform; status summaries still called Stage 06 unstarted | Correct current descriptions and label old handoffs as historical; retain logs; FIXED |
| QA-06 | High, image | Initial Trivy scan: 235 package/advisory entries, including 54 HIGH. Published fixes existed for zstd and shadow; build-only pip also carried advisories | Pin audited runtime base; upgrade libzstd1/passwd/login.defs to verified fixed versions; remove pip after install. Nine package/advisory instances cleared; PARTIALLY FIXED, remaining HIGH triage OPEN |
| QA-07 | Medium deployment evidence | Docker accepted .5 CPU / 512 MiB flags locally, but kernel files and `CgroupDriver=none` did not prove those limits | Local enforcement remains NOT_VERIFIED. Hosted CI independently verified actual kernel limits and completed 48 comparisons/reliability probes; controlled-profile evidence obtained, Render still NOT_VERIFIED |
| QA-08 | Low, static-analysis context | Bandit B311 flags `random.Random(seed)` | Intentional non-cryptographic scientific RNG; not authentication/secrets. Reproducibility requires it; no suppression or algorithm change |

New adversarial backend tests initially produced **8 failures / 54 passes**:
four malformed-path cases, two symlink cases and two forged-report cases. All
were retained and repaired. Nine one-ULP release cases were then added. Final
backend suite: 322 passes, including every original 251 case.

Seven new internal-consistency client cases reproduced the validation gap. An
initially proposed request/response identity restriction conflicted with the
existing Stage 05 test/UX behavior that presents an earlier coherent response
under its actual returned parameters and marks draft differences. That restriction
was not adopted; validation targets contradictions *within* the response. Original
assertions and scientific presentation remain intact.

## Scientific and algorithm correctness

- New Decimal reference: 2.5 IT kWh, PUE 1.75, WUE .3, grid water .4, carbon .2,
  price .07 produce 4.375 facility kWh, .75 direct L, 1.75 indirect L, 2.5 total L,
  .875 kg CO2e and $.30625. Equatorial one-degree latency is independently
  `10 + .02 × 6371.0088 × pi / 180` ms. These are invented arithmetic inputs.
- Twenty-five locally seeded custom workloads, each with three sites / twenty
  jobs, exercise independent arrival ledgers, eligibility subsets (including
  empty), capacity, deadlines, latency limits, all three rankings and normalized
  multi-objective scores. The oracle uses Decimal resource equations and an
  analytic equatorial distance; represented latency is used for exact float tie
  semantics only after independent geometry verification. No production scoring
  or capacity helper builds the oracle.
- Verify every booking, rejection, resource sum, ID set and original-input hash;
  reverse policy invocation order and repeat. Each policy has independent state.
  All-generated-work deadline service remains distinct from completion-conditional
  compliance. No queue, future knowledge or arbitrary discretionary rejection.
- Test exact release and `math.nextafter` one ULP before/after for all policies.
  Existing tests continue to cover simultaneous releases, no feasible sites,
  all rejected, equal facilities, exact ties and deterministic hash-seed replay.
- Decimal percentage cases cover zero denominator, zero/negative change,
  very small/large finite numbers and overflow-to-null. Existing greedy-loss
  counterexample remains -99 L at equal completion; no heuristic benefit is
  assumed. Numeric tolerances are explicit; no favorable clamping introduced.
- Strict completed-ID parity (not counts), exact shared intersection, conditional
  matched sums/caveats, zero service and no overall nonparity savings survive
  API, UI and exports. Matched subsets remain potentially biased.
- All **48** production-container cold/warm responses reproduce the corresponding
  Stage 06 scientific fingerprints after excluding only observational timing.
  The additional same-host control likewise returns identical scientific data.
- Scientific change scope: only validation of hand-constructed invalid reports
  became stricter. Valid engine results, formulas, constraints, normalized scores,
  tie-breaking, fixture constants, assumptions and units are unchanged.

## API, security and reliability

- Additional cases reject malformed Unicode/JSON, excessive nesting, duplicates,
  exponent overflow, bool/string/float coercion, unsupported fields/algorithms and
  extreme invalid seeds/weights. Valid seeds 0 / 2^32-1 and finite extreme weights
  replay correctly with complete outcomes and zero decision preview.
- Existing tests independently rerun streamed/declared byte limits, bounded
  errors, body/compute/output budgets, responsive health, cancellation-held
  permits, cleanup/recovery and full 2,000-job responses. No test removed,
  weakened, skipped or xfailed.
- Actual socket slow-body probe: HTTP 408 after 5,011.82 ms; health during receive
  returned 200 in 3.01 ms. Disconnected caller retained the permit (429), then a
  complete valid comparison recovered. Actual conflicting Content-Length
  framing was rejected by Uvicorn/h11 with 400; subsequent health passed.
- Actual simultaneous maximum requests returned one 200 and one 429; health 200
  (5.31 ms in this single observation). Restart replay was identical; local
  restart-to-health 1,709.04 ms. These are not load/soak or Render wake-up results.
- Source review found no CORS wildcard, arbitrary execution/URL/array input,
  unsafe HTML injection, runtime external API, database/persistent experiment
  or secret-bearing configuration. Credential-pattern scan of tracked/new files
  produced no matches (values never printed); this is not a complete historic
  secret audit. Error envelopes clip fields/messages and omit request values.
- Public routes are documented health/metadata/compare, OpenAPI/docs and static/
  SPA serving. `/api/docs` uses FastAPI's external Swagger assets; dashboard
  assets/inputs/results require no external service. JSON OpenAPI is local.
  No HSTS/full CSP or per-client rate limiter is supplied by this app; edge TLS /
  headers / abuse controls require deployment review. No authenticated or durable
  user state is exposed by the current application.
- Runtime verified as UID 10001, one worker, read-only source/filesystem, no Node,
  no pip and no build CA mount. Source stays root-owned. No effective capabilities
  were observed (`CapEff=0`). These controls do not waive package advisories.

## Dependency and image evidence

[QA_DEPENDENCIES.json](QA_DEPENDENCIES.json) records pip-audit 2.10.1,
npm 11.19.1 and Bandit 1.9.4 output. All 23 pinned application/dev Python packages
and npm's lockfile audit report no known advisories in those feeds. Ruff 0.17.6
is the only added dev dependency; all previous package pins and runtime Python /
frontend dependencies are unchanged. This is not a vulnerability-free claim.

Trivy 0.76.2 scanned the actual runtime image using its downloaded vulnerability
database, then rescanned the patched image against the same database. Binary
archives for Trivy and actionlint were checksum-verified. Full scan captures are
local artifacts; all reported package/advisory pairs and image identities are
retained in [QA_IMAGE_AUDIT.json](QA_IMAGE_AUDIT.json).

| Scanner entries | Before | After |
| --- | ---: | ---: |
| HIGH | 54 | 53 |
| MEDIUM | 84 | 79 |
| LOW | 82 | 81 |
| UNKNOWN | 15 | 13 |
| Total | 235 | 226 |

Fixed: libzstd1 `1.5.7+dfsg-1+deb13u1`; passwd/login.defs
`1:4.17.4-2+deb13u1`; removed build-only pip. Afterward no fixed-version entries
or Python-package advisories are reported by this image scan. Runtime base is
pinned to the actually audited Debian 13 image digest; package/digest pins need
maintenance when upstream repositories change.

**OPEN HIGH:** 53 package/advisory entries represent 13 distinct IDs:
CVE-2026-76642, CVE-2026-78408, CVE-2026-78409, CVE-2026-78410,
CVE-2026-54369, CVE-2025-69720, CVE-2026-119373, CVE-2026-119374,
CVE-2026-119379, CVE-2026-107494, CVE-2026-124709, CVE-2026-16742,
CVE-2026-9538. No fixed Debian package version is reported for them.

These affect util-linux/ACL/ncurses/SQLite/OpenSSL/systemd/Perl source packages.
A runtime maps inspection showed SSL but not SQLite/ncurses/mount/systemd
libraries; the application has no SQL, terminal, mount, archive-upload or QUIC
endpoint. That is useful exposure context, **not proof that every advisory is
inapplicable**. No remote exploit is claimed. Per-advisory vendor/source-backed
reachability/VEX or a patched maintained runtime is still required; no blanket
waiver or severity downgrade has been applied. This unresolved high-advisory
triage blocks the overall gate even though application tests pass.

## Performance and deployment conditions

Image: `sha256:d59b54f1979bb41e574e8f0c4f095e9a1dd8c08df6d1cdb4710c56f81fa0b59e`.
Python 3.12.14; Node 24.22.3 locally / Node 22 in Docker/CI. Local Docker 29.9.2,
rootless VFS, no cgroup driver. No Render service was contacted or created.

[QA_CONTAINER.json](QA_CONTAINER.json) records requested .5 CPU / 512 MiB / zero
swap and actual kernel/config values. Kernel showed the inherited 2-CPU / 8-GiB
parent limits, not the requested per-container values. Enforcement is therefore
**NOT_VERIFIED locally**, regardless of accepted Docker flags. `memory.peak` in
that unverified parent scope is not AquaCompute memory use. Actual application
memory below is `/proc/1/status` RSS/high-water, not total-container memory.

[QA_BENCHMARK.json](QA_BENCHMARK.json): twelve cases × one cold + three warm
requests = 48 actual HTTP comparisons, all 200. Cold means first comparison after
process restart, not cleared OS caches or a Render cold start. Elapsed includes
HTTP/complete response read, excluding client scientific auditing. No own build,
scanner or browser job ran during this matrix. All policies / 50 previews / seed
42; PIDs are restarted per case so VmHWM is cumulative only within that case.

| Jobs | Preset | Cold HTTP ms | Warm median ms (3) | Process HWM MiB | Change vs historical Stage 06 median |
| --- | --- | ---: | ---: | ---: | ---: |
| 50 | typical | 96.38 | 55.63 | 55.87 | +19.44% |
| 50 | heatwave | 91.91 | 51.22 | 55.38 | +0.04% |
| 50 | scarcity | 89.54 | 53.43 | 55.79 | +11.14% |
| 50 | capacity | 100.37 | 53.14 | 55.66 | +7.94% |
| 300 | typical | 255.20 | 202.13 | 63.22 | -4.33% |
| 300 | heatwave | 242.73 | 275.12 | 62.04 | +25.93% |
| 300 | scarcity | 254.98 | 215.15 | 62.62 | +15.37% |
| 300 | capacity | 219.34 | 184.30 | 61.21 | -13.06% |
| 2,000 | typical | 1329.00 | 1192.70 | 98.44 | +6.15% |
| 2,000 | heatwave | 1222.66 | 1314.93 | 98.09 | +17.11% |
| 2,000 | scarcity | 1293.48 | 1253.18 | 98.29 | +9.65% |
| 2,000 | capacity | 1156.67 | 1614.85 | 96.37 | +55.17% |

Largest wire response: 3,593,022 bytes, below the 4,194,304-byte cap. Highest
observed process high-water mark: 98.44 MiB. No production throughput claim.

Historical comparison flagged +25.93% at 300/heatwave and +55.17% at
2,000/capacity. Stage 06 warmed cases differently and used a different host/date /
image. A serial alternating AB/BA control used the **same interpreter/dependencies
and host** for base `f9f8082` and candidate, excluding one warm-up per server/case,
with six measured pairs. [QA_PERFORMANCE_COMPARISON.json](QA_PERFORMANCE_COMPARISON.json)
retains HTTP/body bytes and process CPU tick deltas. Median candidate/base HTTP
ratios were 1.099 (300/heatwave), .890 (2,000/capacity), 1.023 (2,000/typical).
The largest historical difference was not reproduced; these short observations
contain host/allocator/clock noise and do not establish an improvement. Additional
report-validation work is intentional; sustained/constrained production behavior
still needs deployment/load evidence.

## Frontend and accessibility

- Complete workflows at 1440/834/390/320 px use real API/static output. Preserved
  6 smoke tests and 15 integration tests; added 3 keyboard/filter/paging/policy /
  all-details/contradictory-response checks. Final suites: 6 +18 passes.
- Controls, required/optional policies and weights, Run/Reset/retry, chart table
  alternatives, facility selection, job search/filter/pagination, policy trace
  switching, methodology/provenance/technical warnings and JSON/CSV downloads
  were exercised. Draft/previous-result labels remain truthful.
- Every exported row/assignment/resource and policy/matched total reconciles to
  the actual response, including 6,000 CSV rows. Full precision stays in exports;
  displayed rounding, less-than-small-value and N/A semantics remain unchanged.
- Negative/zero/nonparity/empty/infeasible states continue to pass. Synthetic
  labels, WUE boundary, modeled-latency caveat, greedy limits and matched-subset
  bias are visible. No real-world savings or global optimality claim found.
- Keyboard and reduced-motion checks, named scrolling regions, no page-width
  overflow and tested axe WCAG A/AA scans pass, including all expanded details.
  Actual rendered captures reviewed via the headless workflow; no mockups or
  layout/color redesign. This does not establish full WCAG conformance.
- Manual screen-reader/physical-mobile-memory and Firefox/WebKit are
  NOT_VERIFIED. The repository is private, so external GitHub methodology/source
  links require access; public-source visibility/license decisions are a release
  prerequisite, not an account change performed by this audit.

## Exact commands and observed results

Run from repository root; output paths may be chosen outside Git for reruns.

| Command | Actual result |
| --- | --- |
| `make setup-backend` / `make setup-frontend` | PASS, locked installs |
| `make test` | 322 passed, one inherited Starlette/httpx warning, 18.73 s |
| `make lint-backend` | PASS, pinned Ruff E4/E7/E9/F over backend/scripts/test support |
| `.venv/bin/python -m pip check` | PASS, no broken requirements |
| `npm --prefix frontend test` | 61 passed / 5 files, 8.20 s |
| `npm --prefix frontend run lint` | PASS, Oxlint |
| `npm --prefix frontend run typecheck` | PASS, includes browser test sources |
| `npm --prefix frontend run build` | PASS; 118 modules; JS 429.54 kB /125.63 gzip; CSS 25.81 /6.75; HTML .58 |
| `.venv/bin/python scripts/export_openapi.py --check` | PASS |
| `make api-contract && git diff --exit-code -- docs/openapi.json frontend/src/api/schema.d.ts` | PASS, no generated contract/type drift |
| `/workspace/tools/actionlint -shellcheck='' .github/workflows/ci.yml` | PASS, actionlint 1.7.7; separate ShellCheck not claimed |
| `AQUACOMPUTE_TEST_URL=http://127.0.0.1:10001 PLAYWRIGHT_CHROMIUM_EXECUTABLE=/usr/bin/chromium npm --prefix frontend run test:browser` | 6 passed, 32.3 s, final patched production image |
| `AQUACOMPUTE_TEST_URL=http://127.0.0.1:10001 PLAYWRIGHT_CHROMIUM_EXECUTABLE=/usr/bin/chromium npm --prefix frontend run test:integration` | 18 passed, 1.4 min; ordinary cases use final Docker image; seven boundary/failure cases use isolated real-engine test API |
| `docker build --secret id=proxy_ca,src=/etc/ssl/certs/ca-certificates.crt -t aquacompute:stage07-verification .` | PASS, final image above; optional CA not embedded |
| `.venv/bin/python scripts/smoke_container.py --image aquacompute:stage07-verification --name aquacompute-qa --port 10001 --request-limits --keep-running --output harness/QA_CONTAINER.json` | Functional PASS; requested cgroups NOT_VERIFIED, reported explicitly |
| `.venv/bin/python scripts/benchmark.py --base-url http://127.0.0.1:10001 --container aquacompute-qa --samples 3 --output harness/QA_BENCHMARK.json` | 48/48 comparisons pass replay/constraints/accounting and Stage 06 fingerprints |
| `.venv/bin/python scripts/probe_reliability.py --base-url http://127.0.0.1:10001 --container aquacompute-qa --output harness/QA_RELIABILITY.json` | PASS, actual 408/cancellation-held permit/recovery/restart/200+429/health |
| `uvx pip-audit --strict --disable-pip --no-deps -r backend/requirements-dev.txt -f json` | 23 packages, no known advisories; tool warns pins lack artifact hashes |
| `npm --prefix frontend audit --json` | No known advisories in the lockfile audit |
| `uvx bandit -r backend/app -f json` | One LOW B311 intentional simulation RNG, no medium/high; triaged, not suppressed |
| `/workspace/tools/trivy image --scanners vuln --skip-db-update --skip-java-db-update --format json --output /workspace/stage07-trivy-after.json aquacompute:stage07-verification` | Scan executed; 226 OS advisory entries including 53 HIGH remain; image-security acceptance FAIL |
| `git diff --check` | PASS |

The first Trivy scan omitted `--skip-db-update` and actually downloaded its
vulnerability database; the final comparison reused that snapshot. Tool JSON and
local logs retain the exact outcomes. The credential-pattern scan emits paths /
counts only, never values. No Python static type-checker is configured or claimed.

Same-host control reproduction: create a clean detached worktree at `f9f8082`,
start base/candidate Uvicorn with the same venv and STATIC_DIR on 10010/10011,
then run `.venv/bin/python scripts/compare_performance.py --baseline-url
http://127.0.0.1:10010 --candidate-url http://127.0.0.1:10011 --baseline-pid PID_A
--candidate-pid PID_B --output harness/QA_PERFORMANCE_COMPARISON.json`. Both
owned servers were stopped after measurement. Existing work/history was untouched.

## CI and acceptance mapping

No existing GitHub Actions workflow was present. Added a minimal read-only-token
workflow for pull requests targeting main and pushes to main, with full-SHA-pinned
checkout/setup/artifact actions and bounded jobs. It covers locked installs,
backend lint/tests, frontend tests/lint/types/production build, generated contract
regeneration/drift and real API browser journeys. A separate container job builds
the actual image, **requires** kernel-verified .5 CPU / 512 MiB / zero-swap limits,
then records cold/warm and reliability observations as downloadable artifacts.

Published implementation commit
`03714816bb6a6aa053f3a4922da746c872de7eb6` on `stage07-verification` in
[draft PR #8](https://github.com/vinetum/aquacompute/pull/8), targeting main.
[Hosted run 46237770752](https://github.com/vinetum/aquacompute/actions/runs/46237770752)
completed with both `verify` and `container` jobs **SUCCESS**. It checked out
synthetic PR merge `31428a6aef1711004c134899ae2ec826cdf8211c`; fetched and verified
its tree exactly equals the implementation tree
`2ec4f8d3a8939097feed46b4ec9f474a2e09b301`.

The hosted backend suite passed **322 /9.05 s**, with the same one inherited
warning; frontend passed **61 /5 files**; browser suites passed **6 /29.5 s** and
**18 /1.0 min**. Locked installs, dependency consistency, backend/frontend lint,
types, production build, OpenAPI regeneration/drift and actual Docker build /
smoke / restart / reliability checks passed. The injected internal-failure test
logs its expected server exception in the isolated test API. The pinned artifact
action emits a Node 20 deprecation warning while the runner executes it on Node
24; artifact upload succeeded. No failure was hidden or test bypassed.

[QA_HOSTED_CI.json](QA_HOSTED_CI.json) retains job/step outcomes and artifact
identity. Downloaded `container-observations` ZIP, verified SHA-256
`9305ba70c0828a23221ed2124b7fa49167f6c328bf876b8803500a3e25b20031`, and preserved
its three JSON members unchanged in
[QA_HOSTED_CONTAINER.json](QA_HOSTED_CONTAINER.json),
[QA_HOSTED_BENCHMARK.json](QA_HOSTED_BENCHMARK.json) and
[QA_HOSTED_RELIABILITY.json](QA_HOSTED_RELIABILITY.json). This preserves evidence
after the hosted artifact's seven-day retention window.

The Ubuntu 24.04 hosted runner verified cgroup driver `systemd`, `cpu.max=50000
100000`, `memory.max=536870912`, `memory.swap.max=0`, and read-only rootfs. This
is an enforced **.5 CPU /512 MiB /zero-swap** controlled test, not a statement
about current Render plan terms. Hosted runtime image:
`sha256:46c925f6d18c335d0277718734cb8b58e0ab89ed9e088858e2e3377a1d626fcc`.
Its separate build is not claimed to have been rescanned by local Trivy.

All **48 hosted responses** passed independent scientific audits and Stage 06
fingerprints, with no failed responses. Same request matrix/method as the local
run: 12 process restarts, first comparison cold, three warm samples per case.
Hosted verifier used Python 3.12.16; cold means process restart with host caches
retained. VmHWM below is process memory, not total container or parent memory;
the early kernel `memory.peak` capture predates the matrix and is not its peak.

| Jobs | Preset | Hosted cold HTTP ms | Warm median ms (3) | Process HWM MiB |
| --- | --- | ---: | ---: | ---: |
| 50 | typical | 78.03 | 26.12 | 55.27 |
| 50 | heatwave | 65.55 | 25.19 | 55.00 |
| 50 | scarcity | 96.21 | 26.67 | 55.36 |
| 50 | capacity | 50.85 | 36.20 | 55.05 |
| 300 | typical | 230.33 | 169.00 | 61.70 |
| 300 | heatwave | 234.73 | 169.13 | 61.50 |
| 300 | scarcity | 257.84 | 185.26 | 61.88 |
| 300 | capacity | 159.28 | 160.68 | 60.75 |
| 2,000 | typical | 1425.53 | 1388.04 | 97.98 |
| 2,000 | heatwave | 1510.64 | 1549.43 | 97.75 |
| 2,000 | scarcity | 1569.74 | 1536.86 | 98.11 |
| 2,000 | capacity | 1526.36 | 1474.62 | 95.87 |

Largest hosted response was **3,593,022 bytes**; highest observed process VmHWM
**98.11 MiB**. Hosted socket probes observed slow-body **408 /5,001.32 ms** with
health **1.43 ms**, disconnection-held **429** followed by recovery, replay after
restart **1,831.63 ms**, maximum concurrency **200 /1,560.77 ms +429 /2.62 ms**
and health **200 /3.93 ms**. These are short controlled observations, not a soak,
throughput, real-world saving or Render deployment claim. CI success does not
resolve the image advisories or override the Stage 07 gate.

| Acceptance scope | Evidence / status |
| --- | --- |
| SCI-01–10 | Decimal/analytic/generated ledger, original tests, exact Stage 06 fingerprints; PASS |
| API-01–07 | Existing + adversarial HTTP/limits/cancellation/framing, live API/type drift; PASS |
| WEB-01–05 | 61 component +24 browser checks, real reconciliation, bounded Chromium/axe/keyboard evidence; PASS for tested scope |
| INF-01–04 | Actual patched image/build/ports/static/API/SPA/restart/non-root/read-only; PASS locally |
| INF-05 / REL-01 | Current Render Blueprint and actual public deployment: NOT_VERIFIED, later gates |
| OPS-01 | Source/error/secret/dependency review executed; unresolved HIGH image advisory triage OPEN |
| OPS-02 | Real local and hosted observations recorded; .5 CPU /512 MiB /zero-swap enforcement VERIFIED on hosted runner; local enforcement NOT_VERIFIED |
| DOC-01 | Formula/assumption/current-state discrepancies corrected; PASS |

## Remaining risks and exact next action

- **High / OPEN:** remaining high image advisory applicability/patching is not
  resolved. A passing gate requires patched maintained packages or documented,
  vendor/source-backed resolution for each high advisory, followed by image and
  full regression re-verification. The scan does not prove a remote exploit.
- **Medium / OPEN:** real Render plan/schema, public deployment, cold wake-up,
  sustained abuse/load, single-process admission scalability and constrained
  production resource fitness. No external account/service was modified.
- **Low / known:** mutable frontend build-base tag; security package/base pins
  require maintenance; dev TestClient deprecation warning; full manual/cross-
  browser accessibility and public source/license decisions remain unverified.
- Scientific limits remain synthetic constants, generic homogeneous slots,
  no queue, static grid intensities, excluded idle/embodied/network impacts and
  potentially biased matched subsets. No real-world water savings were measured.

**Overall Stage 07: FAIL (security gate), with local and hosted application tests passing.**
Next exact action: `prompts/12_FIX_AND_REVERIFY.md` for the remaining runtime-image
advisories, then repeat Stage 07. `prompts/08_ADVERSARIAL_REVIEW.md` remains blocked
until the Stage 07 gate passes; Stage 08 was not executed.
