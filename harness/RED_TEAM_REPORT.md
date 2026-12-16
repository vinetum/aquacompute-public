# Stage 08 adversarial review

Observed 2026-12-16 (America/Chicago). **Stage 08 gate: PASS for the documented review scope.** The new hosted
build, current scan and enforced-container observations passed. No confirmed
CRITICAL/HIGH defect remains in the exercised scope. Public release: NO-GO
until the later readiness/release gates; no Render deployment was attempted.

## Source, scope and independence

The clean checkout was synchronized without discarding work. GitHub confirms PR
[#8](https://github.com/vinetum/aquacompute/pull/8) merged at 20:55:18 UTC as
`d720fc4278d3ccfad78e1fa6b32412297e98d2a6`; `git ls-remote origin refs/heads/main`
agrees. Its tree equals the preserved Stage 07 head `47989df0`. Created
`stage08-adversarial-review` from that main, targeting main in a new PR.

Read AGENTS/GOALS/PLANS, product/model/test/source/API specifications, generated
contract, status/implementation/QA/integration reports and
[SECURITY_REMEDIATION.md](SECURITY_REMEDIATION.md), then inspected engine,
accounting, generators, policies, comparisons, API/middleware, frontend validation,
presentation, exports, Docker/CI and their tests. Executed the entire Stage 08
prompt. There is no specification conflict requiring a scientific change.

This is a continued AI review session, not independent human certification. To
reduce confirmation bias, new expectations use hand arithmetic, Decimal and
exhaustive enumeration rather than production scoring helpers or prior PASS
labels. Prior raw security evidence was independently checksum/inventory checked.
No formula, scheduler, fixture, frontend behavior, dependency pin, API field or
existing assertion was changed. Seven new tests and a separate resource observer
were added. Every benchmark below describes engineering observations, not water
savings in real facilities.

## Findings and disposition

No confirmed CRITICAL or HIGH defect was found in the exercised scope. Unverified
controls are not asserted safe merely because no exploit was demonstrated.

| ID / severity | Evidence and consequence | Disposition / remediation | Release block? |
| --- | --- | --- | --- |
| RT-01 **MEDIUM** | `backend/app/simulation/policies.py:37` uses binary64 normalization. Raw water `1e-300`, carbon `1e300`, others zero become `(0,1,0,0)`. With equal carbon, a thirsty nearby site wins over a dry farther site despite a strictly positive exact water preference. Executed `backend/tests/test_red_team.py:151`, using Decimal to establish the lost ratio. This is numerical preference loss, not accounting corruption. | **OPEN, explicitly documented** in MODEL_SPEC section 10/API_SPEC. Defaults and comparable-scale weights are unaffected. Existing v1 tests already specify subnormal rounding; changing validation/ranking silently would change that contract. If exact tiny-preference semantics are required, use focused prompt 12 for a versioned weight-range/warning or arithmetic decision and reverify. This diagnostic intentionally preserves existing behavior; it is not a test proving exact weighted preference correctness. | No Stage 08 blocker under the documented floating-point heuristic. Blocks any claim of exact preference preservation for all finite weights. |
| RT-02 **MEDIUM** | `scripts/benchmark.py` samples process RSS/HWM; the early cgroup `memory.peak` in previous smoke evidence predates the matrix. Neither establishes total-container peak or sustained/slow-reader behavior. QA_REPORT already qualifies this correctly. A public deployment could exceed process-only estimates due to socket/page cache or sustained traffic. | **FIXED for the measured maximum/typical scope** by `scripts/review_resources.py` and the new CI step: require exact .5 CPU/512 MiB/no-swap cgroup, record before/after `memory.current/peak/stat/events`, 20 repeated maximum comparisons, eight slow readers and recovery. Local inherited cgroup readings remain unattributable. Hosted results are recorded below; earlier matrix incarnations retain process-HWM evidence only. | Blocks a total-container-memory claim until measured; no claim of production abuse resistance is made. |
| RT-03 **LOW** | Former `docs/MODEL_SPEC.md` section 10 said changing weights changes experiment identity. Proportional raw weights produce identical normalized weights, and very small differences can round away; the experiment hash is intentionally based on effective weights. | **FIXED documentation**: distinguish raw request replay from normalized experiment identity, with the numerical caveat. No hash/scoring behavior changed. | No. |
| RT-04 **LOW** | `harness/QA_REPORT.md:17` still described PR #8 as draft after it merged. Historical STATUS/plan entries also need a current superseding handoff. This could send a new developer back into completed recovery work. | **FIXED current handoff** in QA_REPORT, STATUS, plan and README; dated historical failure/scan evidence is preserved. | No. |
| RT-05 **LOW** | `backend/requirements.txt` pins all 14 versions but has no wheel artifact hashes; the pip audit explicitly warns about this. Docker/CI pins vendor content digests, but no cryptographic publisher-signature/attestation verification was independently executed. Digest integrity is not publisher authentication. | **OPEN maintenance/supply-chain limitation**, not a confirmed compromised dependency. Consider cross-interpreter/platform hash locking and vendor signature/provenance verification with documented identities in a focused hardening change. Do not claim those controls passed. | No current known-advisory blocker; signature verification NOT_VERIFIED. |
| RT-06 **LOW** | Connected GitHub repository metadata reports **private**; no tracked project LICENSE exists. `frontend/src/components/Methodology.tsx` and App source links point to this repository. Anonymous visitors cannot inspect those sources; others have no explicit reuse license. This was also disclosed in Stage 07. | **OPEN owner publication/license decision**. Do not alter visibility or select a license on the owner's behalf. Resolve before advertising a public, reproducible open-source release; keep source/portfolio claims qualified. | Yes for public-source/reuse claims; not a scientific engine or Stage 08 test failure. PR remains draft. |

Counts: **0 CRITICAL, 0 HIGH, 2 MEDIUM, 4 LOW** material findings above (fixed and
open combined). The research limitations below are INFORMATIONAL, not newly
discovered vulnerabilities or grounds for invented security severity.

## Executed minimal counterexamples and independent science

Command: `.venv/bin/python -m pytest backend/tests/test_red_team.py -q` — **7
passed /0.13 s**. All values here are invented test inputs, not production presets.

1. **Thirstier locality baseline:** 2 IT kWh, PUE 1.3, grid water .2 L/facility
   kWh. Nearby WUE 2 gives `2*2 + 2*1.3*.2 = 4.52 L`; farther WUE .4 gives
   `2*.4 + 2*1.3*.2 = 1.32 L`. Local-first selects near, water-aware far.
2. **Lower direct WUE loses:** 3 IT kWh/PUE 2. Near WUE .05/grid 3 gives direct
   .15 + indirect 18 = **18.15 L**. Far WUE 1.2/grid .2 gives 3.6 +1.2 =
   **4.8 L**. Water-aware correctly chooses the higher-WUE, lower-total site.
3. **Equal counts conceal different work:** capacity-one A/B, intensity .5/2
   L/IT kWh, three overlapping jobs. Baseline completes IDs one/two, **24 L /
   42 IT kWh**; water-aware one/three, **21 L /12 IT kWh**. Both complete two
   jobs. Overall difference/percentage are null. Shared job one is 4 versus 1 L,
   conditional **75%**, explicitly a selected subset; no 12.5% full-workload
   saving is valid. Exact ID intersection and bias warnings are asserted.
4. **Greedy can be worse at equal work:** two overlapping 2/40-kWh jobs at those
   sites, no eligibility restrictions. Exhaustive full-service assignments cost
   **24 or 81 L**. Baseline gets 24; greedy water-aware gets 81. Reported difference
   is **-57 L /-237.5%**, with exact service parity, not clamped to zero. This
   falsifies global optimality, not the documented per-arrival heuristic.
5. Reverse policy invocation and job/site input order: identical canonical frozen
   inputs and runs; no mutation/state contamination.
6. Double PUE at fixed 5 IT kWh: direct water stays2 L; indirect1.5 becomes3 L;
   facility energy5 becomes10 kWh. This independently checks the denominators.
7. Extreme weight underflow: RT-01, deliberately exposes a numerical limitation.

Original boundary, one-ULP release/deadline, rejected-resource, zero-water,
negative/nonparity, seeded replay and generated-ledger tests remain intact. Test
quality is mixed in a useful way: schema/serialization tests alone would be
circular evidence for physics, whereas the new hand/Decimal/exhaustive oracles
and prior independent equatorial geometry/interval ledgers challenge actual
equations and constraints. No test count alone establishes empirical validity.

### INFORMATIONAL research limits

- Equations correctly distinguish IT-denominated direct consumptive proxy from
  facility-electricity-denominated grid water, carbon and price. No extra PUE on
  direct water or repeated grid term was found. They estimate **allocated**
  operational impacts under fixed assumptions, not measured marginal impacts.
  Published annual WUE may have a different usage/withdrawal boundary. Missing
  idle/embodied/network energy, cooling dynamics, migration and rebound prevent
  life-cycle or causal real-world conclusions.
- Eight fictional regional sites, homogeneous slots and invented workload/
  intensity distributions are consistently labeled synthetic. Heatwave/scarcity
  transform assumed constants; neither is a weather forecast or stress-index
  conversion to liters. Seed reproducibility is not empirical calibration.
- Local-first is a defensible controlled latency reference, not a representative
  measured incumbent or state-of-the-art scheduler. Chosen site diversity,
  origins and deadline slack can change apparent benefits. With fixed site
  intensities and positive job energy, water-aware's water ranking reduces to
  ranking `WUE + PUE*GWI`; job kWh scales liters but cannot change that ranking
  without feasibility changes. This is simpler than dynamic AI energy scheduling.
- Accepted-job deadline compliance is 100% by construction: admission rejects
  infeasible deadlines. Full generated-job service rate and rejection counts
  convey the losses. Experimental input parity is not a proof of demographic,
  regional or tenant fairness. Conditional matched results remain selection-biased
  even when computed from the correct intersection.
- Per-job feasible-set min/max scores can reverse when alternatives change;
  weights are subjective, not learned or comparable across arrivals. No global
  optimum/Pareto/real-world saving claim was found in the functioning dashboard.

### Architecture and complexity assessment

For J jobs, F facilities and P requested policies, per-arrival feasibility/scoring
is O(P*J*F); heap releases, ordered arrivals, percentile and interval validation
add O(P*J*log J). F=8 and P<=3 are fixed for public requests. Full decision
objects are retained internally before the API preview, so memory is O(P*J*F),
not merely the50 returned decisions. Multiple validation/projection structures
and final JSON bytes explain a peak above response size. The2,000-job limit,
per-job cooperative checkpoints and one compute worker bound this design;
serialization is not hard-preempted by the wall-clock budget.

The engine/policy/accounting/API projection boundary is understandable and the
frontend consumes generated declarations. Repeated aggregation checks trade some
CPU for rejection of forged/inconsistent internal reports. No heavyweight model
framework, speculative service split, shared scheduler state or dead scientific
implementation was identified. Test-only fixture routes stay outside runtime.
No architectural rewrite is justified by this bounded review. Response egress
and connection admission remain distinct from the single compute permit.

## Security, provenance and abuse attempts

Independently verified all **30** files in the preserved security manifest by
SHA-256 and byte count. Reparsed complete local and hosted final scans: each
covers **35 OS packages and all 14 exact locked Python distributions**, with no
findings at any severity. Both identify Wolfi, not an unrecognized empty OS.
Stage 07's old-base scan is a distinct unpatched comparator (60 HIGH entries /
18 IDs on its newer database), not the original application scan's 53/13; these
must not be interchanged. `security-independent.json` retains exact identities.

Dockerfile/CI use pinned runtime and build-tool digests, complete binary-only
Python installs, npm integrity lock, non-root UID10001, one worker and no runtime
shell/Node/uv/compiler/pip module. Raw installed package metadata and SBOMs remain
present; removed ACL/systemd/Perl families are actually absent. No ignore file,
VEX waiver, severity filter or disabled advisory class was found in the scan
command. The gate checks image identity, supported OS metadata, installed
inventories and every Python lock version, and fails on HIGH/CRITICAL. It is not
a general detector of malicious packages or undisclosed vulnerabilities.

Selected rolling maintained vendor runtime reports Python **3.15.3_git20261211**
(dirty vendor branch), glibc 2.44 and OpenSSL 4.0.4; do not describe it as an
unmodified upstream Python release. Exact production-interpreter tests and
cross-runtime fingerprints are required and retained. Digest refreshes, binary
wheel availability and vendor policy/support remain maintenance obligations, not
an indefinite support guarantee or license to trust every future tag.

Public-input review confirms allowlisted presets/counts/seeds/policies, no caller
code/URL/facility payload, 16 KiB streamed cap, 5s body timeout, 2,000 jobs,
50 traces/policy, 4 MiB response cap and cooperative10s compute deadline. Admission
holds the worker permit through cancellation. Socket framing, malformed paths,
safe errors, oversized/nested/duplicate/nonfinite JSON and Unicode are exercised
by the retained suite. Additional actual escaped-surrogate probes returned safe
422, disproving that attempted 500 hypothesis. Limited credential-pattern scanning
of191 tracked files found no matches; historical/complete secret audit is not
claimed. No required runtime external service, durable user state or debug
tracebacks in public errors was found. Swagger UI assets use an external CDN;
the functioning dashboard and JSON API do not need it.

The compute gate ends before completed response transmission; it is not a global
connection/rate/egress limit (`backend/app/api.py:65`). Twelve bounded local slow
readers did **not** establish unbounded memory growth: FDs closed and memory
plateaued. Follow-up isolated eight-reader/recovery observations are recorded.
No OOM, large distributed attack or Render-edge behavior was attempted. Per-client
rate limiting, connection floods, long soak, proxy buffering, TLS/security headers
and production abuse resistance remain NOT_VERIFIED for deployment review;
the absence of a demonstrated exploit is not proof of unexploitable code.

## Frontend and developer/researcher experience

Inspected actual completed desktop1440 and mobile390 captures from production
Docker browser journeys, not mockups, plus automated834/320 checks. The synthetic
banner precedes controls/results; configure -> Run -> comparison -> facility/job
inspection -> methodology -> JSON/CSV is coherent. Policy colors/names and real
API values agree. Exact-ID caveats appear before conditional percentages. Negative,
zero, empty/infeasible, error/loading/offline/retry and changed-draft results are
tested. Normalized weights and network-latency units are visible.

Mobile has a long sequential research document and dense advanced tables; scroll
hints and named keyboard-scrollable regions make additional columns discoverable.
Text/rounding/N/A conventions are explicit. No redesign is justified by the
bounded review. Axe/keyboard/reduced-motion results do not prove full WCAG
conformance; screen readers, physical-device memory, novice user testing,
Firefox/WebKit remain NOT_VERIFIED. RT-06 limits anonymous source reproducibility.

Exports reconcile all rows, assignments, request identity, units, full-precision
resources and matched totals with the actual response, including6,000 maximum
CSV rows. CSV guards formula-leading **text** without corrupting negative numeric
values. JSON exports the last successful response; failed/draft requests do not
relabel previous results. No frontend scientific formula was substituted for API
metrics. Frontend validation is structural/identity/parity validation, not a
second independent physics engine.

## Commands, actual outcomes and measurement limits

Run commands from repository root. Detailed logs/raw JSON are under
`harness/red_team/2026-12-16/`; MANIFEST hashes retained evidence.

| Command | Outcome |
| --- | --- |
| `make test` | **PASS:340**, one inherited Starlette/httpx deprecation warning,22.96s on development Python 3.12 |
| `make lint-backend` / `.venv/bin/python -m pip check` | PASS; no broken requirements |
| `npm --prefix frontend test` | **PASS:61**,18.93s |
| `npm --prefix frontend run lint` / `run typecheck` / `run build` | PASS;118 modules, JS429.54 kB /125.63gzip, CSS25.81 /6.75 |
| `.venv/bin/python scripts/export_openapi.py --check` | PASS |
| `make api-contract && git diff --exit-code -- docs/openapi.json frontend/src/api/schema.d.ts` | PASS, no schema/type drift |
| `/workspace/tools/actionlint -shellcheck='' .github/workflows/ci.yml` | PASS; no separate ShellCheck claim |
| `PLAYWRIGHT_CHROMIUM_EXECUTABLE=/usr/bin/chromium AQUACOMPUTE_TEST_URL=http://127.0.0.1:10001 npm --prefix frontend run test:browser` | **PASS:6 /39.1s**, actual unchanged Stage 07 production artifact |
| Same environment, `npm --prefix frontend run test:integration` | **PASS:18 /1.4min**; ordinary journeys use Docker, adversarial fixtures use separately isolated real-engine test API |
| `npm --prefix frontend audit --json` | PASS: zero known findings |
| `uvx pip-audit --strict --disable-pip --no-deps -r backend/requirements-dev.txt -f json` | PASS:23 packages, zero known findings; missing artifact hashes warned |
| `uvx bandit -r backend/app -f json` | Executed: one LOW B311 local seeded simulation RNG, no medium/high; triaged, not suppressed |
| `.venv/bin/python scripts/smoke_container.py --image aquacompute:stage07-security --name aquacompute-stage08-probe --port 10001 --request-limits --keep-running --output /workspace/stage08-review/stage07-artifact-smoke.json` | Functional PASS; local kernel limits NOT_VERIFIED |
| `.venv/bin/python scripts/review_resources.py --container aquacompute-stage08-probe --output /workspace/stage08-review/resources-final-local.json` | PASS:20 maximum replays, eight slow readers, health/recovery; local limits NOT_VERIFIED |
| `.venv/bin/python scripts/probe_reliability.py --container aquacompute-stage08-probe --output /workspace/stage08-review/reliability-local.json` | PASS:408 slow-body, cancellation-held permit, recovery, restart/replay and200/429 admission |
| Hosted `docker build --target backend-tests .` / `docker build --no-cache --pull -t aquacompute:ci .` | PASS:340 production-interpreter tests and actual clean image build |
| Hosted `trivy image --scanners vuln --list-all-pkgs --format json --output "$RUNNER_TEMP/qa-evidence/image-scan.json" aquacompute:ci` plus `scripts/verify_image_scan.py` | PASS: identity/OS/Python coverage, all severities zero |
| Hosted `.venv/bin/python scripts/review_resources.py --container aquacompute-ci-qa --base-url http://127.0.0.1:10001 --require-limits --output "$RUNNER_TEMP/qa-evidence/red-team-resources.json"` | PASS: exact limits,20 maximum replays, eight slow readers, recovery; current-cgroup peak106.875 MiB |
| Render/Blueprint/live URL | NOT_RUN, deliberately outside Stage 08; not a deployment PASS |

The existing local artifact is image ID
`sha256:9afbe4f2c11cc6f2a306a2c8819b326b340847d2ca21c1c921af145a5bc4aae1`;
all 17 deployed Python source hashes independently equal updated main. The three
compiled frontend file hashes also exactly equal the current local build; final
image layer prefix matches the pinned vendor base. See artifact-binding.json. The main
tree equals its original source tree; app/frontend/dependency/build inputs remain
unchanged in Stage 08. This is reuse of a verified artifact, **not a new local
clean build claim**. Hosted CI must rebuild/rescan the new PR commit.

One initial local browser attempt mistakenly overlapped the resource probe on the
same single-admission server; four tests failed before both were interrupted.
That harness mistake is retained in a log and excluded from measurements. Both
were rerun separately; no product fix, assertion change or hidden retry was used.
The initial isolated measurement included client replay auditing in its elapsed
timer; the final observer explicitly stops timing after HTTP body read. Only the
final isolated measurements are comparable to Stage 07 HTTP timings.

Historical Stage 07 warm medians are three samples/case, process restart is not
cache-cleared machine/Render cold start, RSS is not container memory, and neither
those samples nor20 sequential replays establish throughput or tail latency.
Current cgroup peak covers its current incarnation after the last restart, prior
checks in that incarnation and the short docker-exec observer. It does not cover
earlier restarted matrix cases. Record the pre-observation peak so a cumulative
peak is not misrepresented as a reset, application-only allocation measurement.
Cgroup accounting measures charged memory, not the sum of every shared resident
page in process RSS; these two numbers are not interchangeable.

Final isolated local observer:20 maximum requests, seed 42/typical/all three
policies/50 previews; **834.83–1,322.45 ms**, median946.22 ms HTTP through body read,
maximum3,578,274 response bytes. Process RSS104.06 MiB before,105.78 MiB after
sequential requests,106.94 MiB after slow-reader hold/recovery; cumulative process
HWM110.36 MiB, seven FDs after recovery. Warmed allocator state is retained;
this small increase and plateau do not prove absence of a long-run leak. Local
cgroup memory/profile is NOT_VERIFIED. No own browser/build/scanner job ran during
this final measurement. See raw resources/reliability and local-summary JSON.

## Hosted artifact, measurements and final gate

[Run 49908401801](https://github.com/vinetum/aquacompute/actions/runs/49908401801)
completed both jobs **SUCCESS** on implementation `3b093046c406b29616c0d12d61b549e4df8bcb90`.
Fetched its synthetic merge `5d97b3b109380ef10d0db82c9326f2753e8d51f8` and verified
its entire tree equals that head: `986716e21ef775cb87fce5d3f2b4f98b358c5f2a`.
The follow-up commit contains review text/raw evidence only, with the same tested
application, tests, observer, dependencies, build inputs and workflow. Final-head
CI status is reported in the PR handoff rather than inserting self-referential
commit IDs into this report.

Hosted results: **340 backend /6.92s** on development Python 3.12.16; **340 /6.24s**
on the exact vendor production interpreter; **61 frontend**, **6 browser /20.3s
+18 /50.1s**. Lint/types/build/contracts, clean Docker/static/API/non-root/read-only,
48 scientific replay/constraint/accounting comparisons, 408/cancellation/restart/
admission and new resource tests pass. Browser CI uses its production-mode host
server; the separate container job verifies the actual newly built image. Local
browser tests targeted the source/assets-identical production artifact.

New runtime image **ID** (not a published registry manifest digest):
`sha256:a183dac4feef8f66d686e9e4a54815c7b84da455f32acf8c0d1d6dda1c800d51`.
Trivy **0.77.0**, checksum-pinned binary, downloaded current available DB at
**2026-12-16T21:25:03.819321201Z**, DB updated
**2026-12-16T19:08:46.362651016Z**. Scan covers 35 OS/all 14 exact locked Python
packages: **0 CRITICAL /0 HIGH /0 MEDIUM /0 LOW /0 UNKNOWN**. No new HIGH/CRITICAL
finding versus the Stage 07 final scan. Evidence gate independently reran against
this image ID and the container report agrees on identity.

Artifact 17050476754 ZIP SHA-256
`8849f869811168bbd618efe44f0ef9546277a5e0c099cb7dba4abbfe9c52ad7d` verified.
All six raw members are preserved unchanged with `hosted-` prefixes, plus job/
source identities, independent scan assessment and summary, beyond seven-day
hosted retention. MANIFEST hashes the retained files. The pinned upload action
reports its existing Node20 deprecation while being forced to Node24 by GitHub;
upload succeeds. No test/scan was skipped or loosened.

### Enforced profile and observed performance

Kernel/Docker agree on **cpu.max50000/100000**, **memory.max536870912**,
**memory.swap.max0**, read-only rootfs, UID10001 and one worker. This is a
controlled .5 CPU/512 MiB/no-swap test, not current Render plan/deployment proof.
No scanner/build/browser job ran on the same runner during container measurements.

Matrix method is unchanged: 12 cases, restart per case, first comparison cold,
three warm repetitions, all policies/50 previews/seed 42. No failed responses;
maximum wire size **3,593,022 bytes**. Process HWM maximum **109.63 MiB**.

| Jobs | Preset | Warm median HTTP ms | Observed difference vs Stage 07 security run | Process HWM MiB |
| --- | --- | ---: | ---: | ---: |
| 50 | typical | 30.33 | +31.96% | 65.25 |
| 50 | heatwave | 30.39 | +30.67% | 66.31 |
| 50 | scarcity | 30.36 | +38.91% | 66.36 |
| 50 | capacity | 31.25 | +5.87% | 65.16 |
| 300 | typical | 170.44 | +13.07% | 72.63 |
| 300 | heatwave | 217.43 | +43.12% | 72.52 |
| 300 | scarcity | 171.74 | +16.01% | 72.77 |
| 300 | capacity | 164.14 | +69.19% | 72.18 |
| 2000 | typical | 1345.98 | +38.29% | 108.50 |
| 2000 | heatwave | 1357.50 | +42.21% | 109.63 |
| 2000 | scarcity | 1336.38 | +39.20% | 108.51 |
| 2000 | capacity | 1266.24 | +42.38% | 107.81 |

These **higher measured latencies are retained**, not called an improvement or
hidden behind a PASS label. Different hosted runner allocations and short samples
prevent attribution to a code regression; application/runtime/dependency/build
inputs are unchanged. The largest absolute increase is about 403 ms at2,000 jobs;
all remain within the tested budget. A same-host paired control would be needed
before claiming a causal regression. No throughput/p95/production claim follows.

New sustained probe:20 successive maximum/typical comparisons, identical
scientific payloads excluding timing, **1,222.68–1,400.58 ms HTTP**, median
**1,322.36 ms**, maximum3,578,274 bytes. Eight additional slow readers receive200;
health and a subsequent maximum comparison recover. Current cgroup charged peak
rises **87.73 ->106.875 MiB**; all `max`, `oom`, `oom_kill`, `oom_group_kill` and
`sock_throttled` counters remain 0. Sampled process RSS rises93.94 ->108.44 MiB after
20 replays and reaches113.73 MiB in slow-reader hold, then106.91 MiB after recovery;
FDs return to 7. Allocation/cache retention is visible, but this bounded sequence
does not establish an unbounded leak or prove a long soak safe. Charged cgroup
memory can be below RSS because shared-page charges differ. Earlier restarted
matrix cases have process-HWM evidence only, not this cgroup's peak.

Live reliability: slow-body408 after 5,002.35 ms, health 1.42 ms during receipt;
disconnected worker retains429 until completion, subsequent recovery; restart
replay identical in 1,772.71 ms; concurrent maximum200 /1,248.53 ms +429 /2.80 ms,
health200 /3.26 ms. These are individual controlled observations.

**Stage 08 PASS**, under TEST_PLAN's bounded review gate: required falsification
attempts/counterexamples executed, no confirmed CRITICAL/HIGH issue, scientific
invariants maintained and available local/hosted checks pass. RT-01's explicitly
documented extreme numerical limit and RT-05 supply-chain verification limits
remain open; no claim requiring them to be solved is made. RT-06 still blocks
public-source/reuse claims, so [PR #9](https://github.com/vinetum/aquacompute/pull/9)
stays **draft**. Public release remains **NO-GO** until owner publication/license
choices and Stage 09/10 readiness/release evidence. This is not Render approval.

Exact next stage: **`prompts/09_RENDER_READINESS.md`**, only on explicit invocation.
If exact tiny-weight preservation is required, first run
`prompts/12_FIX_AND_REVERIFY.md` focused on RT-01 with an explicit versioned
contract decision, then repeat relevant gates. Neither prompt is executed here.
