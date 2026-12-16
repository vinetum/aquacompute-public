# Stage 08 adversarial review

Observed 2026-12-16 (America/Chicago). **Gate: NOT_VERIFIED pending the new hosted
build, current scan and enforced-container observations.** Public release: NO-GO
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
| RT-01 **MEDIUM** | `backend/app/simulation/policies.py:37` uses binary64 normalization. Raw water `1e-300`, carbon `1e300`, others zero become `(0,1,0,0)`. With equal carbon, a thirsty nearby site wins over a dry farther site despite a strictly positive exact water preference. Executed `backend/tests/test_red_team.py:130`, using Decimal to establish the lost ratio. This is numerical preference loss, not accounting corruption. | **OPEN, explicitly documented** in MODEL_SPEC section 10/API_SPEC. Defaults and comparable-scale weights are unaffected. Existing v1 tests already specify subnormal rounding; changing validation/ranking silently would change that contract. If exact tiny-preference semantics are required, use focused prompt 12 for a versioned weight-range/warning or arithmetic decision and reverify. This diagnostic intentionally preserves existing behavior; it is not a test proving exact weighted preference correctness. | No Stage 08 blocker under the documented floating-point heuristic. Blocks any claim of exact preference preservation for all finite weights. |
| RT-02 **MEDIUM** | `scripts/benchmark.py` samples process RSS/HWM; the early cgroup `memory.peak` in previous smoke evidence predates the matrix. Neither establishes total-container peak or sustained/slow-reader behavior. QA_REPORT already qualifies this correctly. A public deployment could exceed process-only estimates due to socket/page cache or sustained traffic. | **Verification gap being closed** by `scripts/review_resources.py` and the new CI step: require exact .5 CPU/512 MiB/no-swap cgroup, record before/after `memory.current/peak/stat/events`, 20 repeated maximum comparisons, eight slow readers and recovery. Local inherited cgroup readings remain unattributable. Hosted results pending below. | Blocks a total-container-memory claim until measured; no claim of production abuse resistance is made. |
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
   **24 or81 L**. Baseline gets 24; greedy water-aware gets81. Reported difference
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

## Security, provenance and abuse attempts

Independently verified all **30** files in the preserved security manifest by
SHA-256 and byte count. Reparsed complete local and hosted final scans: each
covers **35 OS packages and all14 exact locked Python distributions**, with no
findings at any severity. Both identify Wolfi, not an unrecognized empty OS.
Stage 07's old-base scan is a distinct unpatched comparator (60 HIGH entries /
18 IDs on its newer database), not the original application scan's53/13; these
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
(dirty vendor branch), glibc2.44 and OpenSSL4.0.4; do not describe it as an
unmodified upstream Python release. Exact production-interpreter tests and
cross-runtime fingerprints are required and retained. Digest refreshes, binary
wheel availability and vendor policy/support remain maintenance obligations, not
an indefinite support guarantee or license to trust every future tag.

Public-input review confirms allowlisted presets/counts/seeds/policies, no caller
code/URL/facility payload, 16KiB streamed cap, 5s body timeout, 2,000 jobs,
50 traces/policy, 4MiB response cap and cooperative10s compute deadline. Admission
holds the worker permit through cancellation. Socket framing, malformed paths,
safe errors, oversized/nested/duplicate/nonfinite JSON and Unicode are exercised
by the retained suite. Additional actual escaped-surrogate probes returned safe
422, disproving that attempted 500 hypothesis. Limited credential-pattern scanning
of191 tracked files found no matches; historical/complete secret audit is not
claimed. No required runtime external service, durable user state or debug
tracebacks in public errors was found. Swagger UI assets use an external CDN;
the functioning dashboard and JSON API do not need it.

The compute gate ends before completed response transmission; it is not a global
connection/rate/egress limit (`backend/app/api.py:59`). Twelve bounded local slow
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
| `make test` | **PASS:340**, one inherited Starlette/httpx deprecation warning,22.96s on development Python3.12 |
| `make lint-backend` / `.venv/bin/python -m pip check` | PASS; no broken requirements |
| `npm --prefix frontend test` | **PASS:61**,18.93s |
| `npm --prefix frontend run lint` / `run typecheck` / `run build` | PASS;118 modules, JS429.54kB /125.63gzip, CSS25.81 /6.75 |
| `.venv/bin/python scripts/export_openapi.py --check` | PASS |
| `make api-contract && git diff --exit-code -- docs/openapi.json frontend/src/api/schema.d.ts` | PASS, no schema/type drift |
| `/workspace/tools/actionlint -shellcheck='' .github/workflows/ci.yml` | PASS; no separate ShellCheck claim |
| `PLAYWRIGHT_CHROMIUM_EXECUTABLE=/usr/bin/chromium AQUACOMPUTE_TEST_URL=http://127.0.0.1:10001 npm --prefix frontend run test:browser` | **PASS:6 /39.1s**, actual unchanged Stage07 production artifact |
| Same environment, `npm --prefix frontend run test:integration` | **PASS:18 /1.4min**; ordinary journeys use Docker, adversarial fixtures use separately isolated real-engine test API |
| `npm --prefix frontend audit --json` | PASS: zero known findings |
| `uvx pip-audit --strict --disable-pip --no-deps -r backend/requirements-dev.txt -f json` | PASS:23 packages, zero known findings; missing artifact hashes warned |
| `uvx bandit -r backend/app -f json` | Executed: one LOW B311 local seeded simulation RNG, no medium/high; triaged, not suppressed |
| `scripts/smoke_container.py --image aquacompute:stage07-security --name aquacompute-stage08-probe --port 10001 --request-limits --keep-running --output ...` (with `.venv/bin/python`) | Functional PASS; local kernel limits NOT_VERIFIED |
| `.venv/bin/python scripts/review_resources.py --container aquacompute-stage08-probe --output ...` | PASS:20 maximum replays, eight slow readers, health/recovery; local limits NOT_VERIFIED |
| `.venv/bin/python scripts/probe_reliability.py --container aquacompute-stage08-probe --output ...` | PASS:408 slow-body, cancellation-held permit, recovery, restart/replay and200/429 admission |
| New clean image build, production-interpreter340 tests, current image scan and exact limited-resource probe | NOT_VERIFIED until hosted run completes |
| Render/Blueprint/live URL | NOT_RUN, deliberately outside Stage08; not a deployment PASS |

The existing local artifact is image ID
`sha256:9afbe4f2c11cc6f2a306a2c8819b326b340847d2ca21c1c921af145a5bc4aae1`;
all17 deployed Python source hashes independently equal updated main. The main
tree equals its original source tree; app/frontend/dependency/build inputs remain
unchanged in Stage08. This is reuse of a verified artifact, **not a new local
clean build claim**. Hosted CI must rebuild/rescan the new PR commit.

One initial local browser attempt mistakenly overlapped the resource probe on the
same single-admission server; four tests failed before both were interrupted.
That harness mistake is retained in a log and excluded from measurements. Both
were rerun separately; no product fix, assertion change or hidden retry was used.
The initial isolated measurement included client replay auditing in its elapsed
timer; the final observer explicitly stops timing after HTTP body read. Only the
final isolated measurements are comparable to Stage07 HTTP timings.

Historical Stage07 warm medians are three samples/case, process restart is not
cache-cleared machine/Render cold start, RSS is not container memory, and neither
those samples nor20 sequential replays establish throughput or tail latency.
Current cgroup peak includes the whole container lifetime, prior checks and the
short docker-exec observer. Record the pre-observation peak so a cumulative peak
is not misrepresented as a reset, application-only allocation measurement.

Final isolated local observer:20 maximum requests, seed42/typical/all three
policies/50 previews; **834.83–1,322.45ms**, median946.22ms HTTP through body read,
maximum3,578,274 response bytes. Process RSS104.06MiB before,105.78MiB after
sequential requests,106.94MiB after slow-reader hold/recovery; cumulative process
HWM110.36MiB, seven FDs after recovery. Warmed allocator state is retained;
this small increase and plateau do not prove absence of a long-run leak. Local
cgroup memory/profile is NOT_VERIFIED. No own browser/build/scanner job ran during
this final measurement. See raw resources/reliability and local-summary JSON.

## Hosted artifact and final gate

Pending the new PR's actual run, image scan/inventory, resource/recovery results
and final source binding. RT-02 stays NOT_VERIFIED until that evidence exists.
No readiness, public deployment, cross-browser/manual-a11y or publisher-signature
verification is implied by application tests.

Next: complete this Stage08 evidence first. Only after Stage08 PASS, exact next
stage is `prompts/09_RENDER_READINESS.md`, on explicit invocation. If a serious
defect or hosted gate fails, use `prompts/12_FIX_AND_REVERIFY.md` focused on that
finding and repeat08. Neither prompt is automatically executed here.
