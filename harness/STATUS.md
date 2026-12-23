# AquaCompute implementation status

**PUBLIC_DEMO_VERIFIED · Stage 10 complete at `6f34377`.** [Live demo](https://aquacompute-demo.onrender.com) · [Release report](RELEASE_REPORT.md) · [Public source](https://github.com/vinetum/aquacompute-public)

## Dispatch Blue

**Local application checks PASS · revised public deployment NOT_VERIFIED.** Based on public main `3d5fe95` (PR #1). The [31 recorded Stage 10 checks](RELEASE_REPORT.md#evidence-by-acceptance-criterion) apply to the earlier demo. Methodology now names that revision and preserves the scientific caveats. No changes to the engine, policy selection rules, generated contract, exports or deployment configuration.

- The workbench places parity above totals, uses a shared water axis, and links the trace to the full decision inspector. It retains the numeric controls, workload slider and separate JSON/CSV actions. Adapted the policy markers, non-color warning cues, focus visibility and allocation regression from open PR #2. The visual treatments overlap, so review this branch independently.
- `make lint-backend test api-contract` passed Ruff and 344 tests with one Starlette/httpx deprecation warning. `.venv/bin/python scripts/export_openapi.py --check`, `git diff --exit-code -- docs/openapi.json frontend/src/api/schema.d.ts` and `.venv/bin/python -m pip check` passed.
- `make lint-frontend test-frontend typecheck build` passed lint, 61 tests, TypeScript and the production build. `PLAYWRIGHT_CHROMIUM_EXECUTABLE=/usr/bin/chromium make test-browser test-integration` covered 7 dashboard and 18 integration checks, including axe, navigation, inspection, exports, failure recovery, parity and replay. Browser automation does not establish complete WCAG conformance or physical-device usability.
- Served each build with `APP_ENV=production STATIC_DIR="$PWD/frontend/dist" .venv/bin/python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 10025 --workers 1 --no-access-log`. `.venv/bin/python scripts/smoke_foundation.py --base-url http://127.0.0.1:10025` passed. Retrieved all three local webfonts and both license notices and compared bytes against source.
- Additional Playwright review captured initial, two-policy, three-policy, facilities, decisions and methodology views at 320, 390, 834, 1366 and 1440 CSS pixels. At each width, compared parsed POST bodies and responses with the pre-edit build on main. All ten matched after excluding only response `timing`. Used Typical, 300 jobs, seed 42, 10 previews, default pair and then all policies with four unit weights. Adjusted hatching, the short-screen rail and navigation after inspecting the rendered views. A 2,000-job run with a ten-digit seed exposed horizontal scrolling inside the seed field on tablets. Reduced its padding and type size at intermediate widths and added a maximum-seed fit check. WebKit also reported overflow at 1366 and 1440 px on `845fd02`, so the wide rail now leaves extra room for the caret. The same assertion runs on all three engines.
- Local `docker build --secret id=proxy_ca,src=/etc/ssl/certs/ca-certificates.crt -t aquacompute:dispatch-blue .` stopped while extracting the Node base layer due to disk exhaustion. Local container NOT_VERIFIED. Use the pull request's Actions run for the final commit's container, scan, resource, Chromium, Firefox and WebKit checks. The previous MEDIUM advisory stays separate maintenance.
- Next action is owner review. Repeat [live verification](../docs/RENDER_GUIDE.md#verify-the-live-service) only after a separately approved deployment. No Stage 11 work.

## Live release checks

**REL-01 PASS, December 22, 2026 UTC.** The public URL served the compiled application and ran comparisons. The owner identified [6f34377](https://github.com/vinetum/aquacompute-public/commit/6f34377420a0249f50d820dae8183d6792f9c9fe) as the Docker deployment on Render Free. This documentation review on `docs/verify-render-release` updates the README, Render guide, release report and this log. No application change or redeployment.

- Rechecked the [workflow on the deployed source](https://github.com/vinetum/aquacompute-public/actions/runs/50903665992). All four jobs passed. Logs show 344 backend tests on each interpreter, 61 frontend tests, Chromium 6 + 18, Firefox 6 + 3 and WebKit 6 + 3. The production build, image security gate, resource limits and restart checks passed in CI. These checks resolve the earlier local build limitation.
- Ran `npm --prefix frontend ci --offline`, `make setup-backend` and `make build`. The first browser test invocation stopped before running tests because the auxiliary test server needed the compiled UI. Building the UI resolved it. All selected journeys targeted the external origin.
- Ran the commands below with a fresh headless Chromium session. Smoke checks passed for health, HTML, both assets, license notices and both JSON 404 paths. Five Playwright tests passed with zero retries or skips. Desktop, tablet and mobile flows included JSON/CSV checks, inspection, methodology, replay and an offline retry. Browser checks also verified direct SPA reload and signed-out access to the repository, model, sources and license.
- Used the [guide's request](../docs/RENDER_GUIDE.md#verify-the-live-service) twice and repeated it at 2,000 jobs with 50 decision previews per policy. Compared parsed responses excluding only `timing` and ran `audit(data)` from [verify_integration.py](../scripts/verify_integration.py) on each. Both workloads matched local `execute_comparison` output. Live metadata and OpenAPI matched the checked source. Requesting 2,001 jobs returned 422. [Observed timings and accounting](RELEASE_REPORT.md#live-render-verification) are individual observations.
- **Cold start.** After a 16-minute audit pause, a fresh Chromium session saw the Render wake page (503), three aborted requests during refresh and automatic recovery. The dashboard was ready in 19.11 s. A fresh health check and 300-job comparison returned 200. The scientific response matched the pre-idle result exactly after removing timing.
- **Owner checks.** Review Render Events, Logs, usage, billing and automatic update settings privately. The pre-launch caveat in the deployed Methodology panel is outdated for this tested URL. RT-01 and RT-05 remain documented limitations. No high-severity issue was observed. Stage 11 (`prompts/11_POST_LAUNCH.md`) requires a separate request.

```bash
BASE=https://aquacompute-demo.onrender.com
.venv/bin/python scripts/smoke_foundation.py --base-url "$BASE"
PLAYWRIGHT_CHROMIUM_EXECUTABLE=/usr/bin/chromium AQUACOMPUTE_TEST_URL="$BASE" \
  npm --prefix frontend run test:integration -- \
  --grep 'complete reproducible user journey|maximum workload retains|backend network unavailability' \
  --reporter=list,json --timeout=120000
```

## Historical verification

The entries below preserve decisions at the time of each review. The live release checks above supersede earlier deployment and visibility holds. Keep the original development repository private permanently.

## Source export verification · 2026-12-21 UTC

- **History.** The owner verified the encrypted backup. The private main ref and 24 other refs matched the snapshot. See the [export procedure and licensing review](../docs/PUBLICATION.md). All 35 original commit IDs changed. Checked all messages, dates, ordered parents and retained Git tree entries against the original. The 90 private archive objects and original commit IDs are absent from the filtered object database. Filtering preserved the replay fixture, dependency locks, simulation, schedulers, API and tests.
- **Links.** Two dashboard source links and both methodology links now use the independent repository. Updated onboarding and labeled private references. Earlier revisions, IDs, reviews and CI results in historical reports describe the original development repository. Check [Actions](https://github.com/vinetum/aquacompute-public/actions) for the exact source revision under review.
- **Local checks.** `make setup`, `.venv/bin/python -m pip check`, `make lint-backend test` (344 passed, one Starlette warning), `make lint-frontend test-frontend typecheck build` (61 passed), `.venv/bin/python scripts/export_openapi.py --check`, `make api-contract` with no generated diff and `actionlint .github/workflows/ci.yml` passed. Checked all seven bundled license texts, the MIT and Vite notices and four compiled GitHub URLs.
- **Scientific checks.** One local Uvicorn worker served the production build. `.venv/bin/python scripts/smoke_foundation.py --base-url http://127.0.0.1:10025` and `.venv/bin/python scripts/verify_integration.py --base-url http://127.0.0.1:10025 --samples 2 --output ../matrix.json` passed. All four presets, three policies and 50, 300 and 2,000 jobs passed replay, accounting, feasibility and comparison checks.
- **Security.** `npm --prefix frontend audit --json` and `uvx pip-audit --strict --disable-pip --no-deps -r backend/requirements-dev.txt -f json` found no known vulnerabilities in the locks. Gitleaks 8.30.1 reported zero findings on the filtered history's decoded objects and export files. Review the destination independently after transfer.
- **Local limits.** A Docker build on the Cloud VFS storage driver exhausted the local disk and interrupted browser checks. Released temporary build cache and reinstalled locked frontend packages. `PLAYWRIGHT_CHROMIUM_EXECUTABLE=/usr/bin/chromium make test-browser test-integration` then passed all 6 browser and 18 integration tests. The production image and cross-browser checks require confirmation on the destination's hosted workflow. No live deployment or public visibility change was authorized.

## Historical stage gates

**Stage 00 gate:** PASS for orientation/planning only; no application readiness implied.
**Stage 01 gate:** PASS for the web foundation; full simulator/release gates remain open.
**Stage 02 gate:** PASS for immutable inputs, capacity/feasibility primitives and scientific accounting only.
**Stage 03 gate:** PASS for three greedy policies, decision traces and workload-controlled comparisons.
**Stage 04 gate:** PASS for typed health/metadata/compare, scientific integration, safe failures and bounded work/output; Render NOT_VERIFIED.
**Stage 05 gate:** PASS for API-backed dashboard, scientific presentation, controls/inspection/exports and local verification; Render NOT_VERIFIED.
**Stage 06 gate:** PASS for local checkpoints A–D, full-stack journeys, exports, replay and production Docker evidence; independent QA/deployment gates remain open.
**Stage 07 gate:** PASS for documented QA scope; all 13 original HIGH IDs patched/removed, full local/hosted checks pass. See SECURITY_REMEDIATION.md.
**Stage 08 gate:** PASS for documented falsification/review scope, no confirmed CRITICAL/HIGH issue. Extreme weight-ratio rounding and supply-chain verification limits disclosed; public-source/reuse claims blocked pending owner decisions. See RED_TEAM_REPORT.md.
**Stage 09 gate — PASS** for local Docker, API, assets, current public Blueprint schema and owner handoff. Live Render NOT_VERIFIED.
**Stage 10 gate — PASS.** The 30 pre-deployment criteria and [live REL-01](#live-release-checks) passed.

**Stage 00 source (historical):** private development repository, `main` at `43ee1ac0f5e82ab3b4c6e44b809d383414d59890`.
No checkout was attached. All 35 tracked blobs were read through the GitHub connection
and materialized locally; their Git blob hashes are checked against the recursive tree.
Local branch `orientation-plan`, snapshot baseline `699ce6b3f91fc810f2d4903f81ebd8af2c46baec`
is a local snapshot commit, NOT an upstream commit. Upstream uncommitted changes are
not observable. No remote writes or pushes were performed during Stage 00.

## Publication preparation after Stage 10 (historical)

Owner approved MIT for original work and a private archive. Added licensing, built UI notices, a notice smoke check and publication instructions. Reviewed source references, scientific claims, portfolio wording and dependency terms. No model, scheduler, API or deployment change. GitHub source links still require access. Local Git author and committer configured with the GitHub-linked no-reply identity.

- **Private baseline** — restored a mirror from a verified bundle, compared refs and ran `git fsck --full --strict`. The [procedure and inventory](../docs/PUBLICATION.md) cover all branches, tags, available PR heads, Git objects, decoded archives and accessible hosted evidence. Found personal metadata in 30 of 33 commits. Offline rehearsal retained all commits and merge structure. No GitHub history rewrite.
- **Privacy and security** — `gitleaks dir --redact=100 --no-banner <private-directory>` on decoded history flagged eight public signing fingerprint matches. Zero findings in the minimized rehearsal and downloaded hosted evidence. No credential confirmed. `npm --prefix frontend audit --json` and `UV_SYSTEM_CERTS=true REQUESTS_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt uvx pip-audit --strict --disable-pip --no-deps -r backend/requirements-dev.txt -f json` found zero known vulnerabilities in the locks.
- **Regression** — `make lint-backend test` passed with 344 backend tests and one Starlette deprecation warning. `make setup-frontend lint-frontend test-frontend typecheck build` passed with 61 frontend tests. `.venv/bin/python scripts/export_openapi.py --check` passed.
- **Packaged assets** — locally served the production build with one Uvicorn worker. `.venv/bin/python scripts/smoke_foundation.py --base-url http://127.0.0.1:10005` passed, including both notices. `PLAYWRIGHT_CHROMIUM_EXECUTABLE=/usr/bin/chromium AQUACOMPUTE_TEST_URL=http://127.0.0.1:10005 make test-browser test-integration` passed 6 browser and 18 integration checks. Consult the publication PR for hosted checks on its exact head.
- **Public source gate — FAIL for the original repository.** Before merging, verify GitHub web email privacy settings. Secure an encrypted durable backup, repeat export on merged main, correct destination links and validate a fresh independent private repository before a visibility decision. Public URL and REL-01 remain NOT_VERIFIED. No stage transition. `prompts/11_POST_LAUNCH.md` applies only after an authorized launch.

## Phase 10

Verified GitHub PR #10 merged on 2026-12-17 at `98bfddad0a5c442753ab19f294bc7935ca3dc31c`. Verified ancestry and identical tree for Stage 09 head `c43fb7e`. Fetched and fast-forwarded clean main, then branched. The prior reports and phase entries below are historical.

- Read the release contract, project documents and evidence. Confirmed checksums of 30 Stage 07, 34 Stage 08 and 13 Stage 09 evidence files. The [release report](RELEASE_REPORT.md) maps every acceptance ID, includes demo, interview and résumé material and separates merge, publication, deployment and demo decisions.
- Corrected README onboarding, CSV scope, accounting boundaries, roadmap deployment language and starter-kit context. No changes to scientific, dashboard or API source. Local seed-42 replay and browser checks confirmed 284 and 285 completed jobs, 276 in common and no overall percentage for unequal work.
- Added two CI browser jobs in `b226996`. Run 50161875800 failed on Firefox 159 (five crashes during axe evaluation). Local Firefox also crashed reading table cells. Reproduced with the pinned browser. Updated only Playwright dev packages to 1.66.0 in `f427aa5`. Same assertions passed on Firefox 162 and WebKit 27.2, six dashboard and three journey checks each. No skips added to existing tests. GitHub Actions on the corrected implementation passed all four jobs, including 344 tests per Python interpreter, 61 frontend tests, 24 Chromium checks, clean production build, direct image scan and both resource profiles.
- Local storage pressure interrupted simultaneous browser provisioning and Docker builds on rootless VFS. Retried separately after freeing temporary space. A clean build completed with image ID `sha256:5c0c481bfa4a94f67ba08b0182c5a1e6fcb86a3ad25cb9b12715a62bd8c4edd1`, 82,639,229 bytes. Docker smoke passed. Local cgroup enforcement remains NOT_VERIFIED. Use the report's hosted measurements. Image IDs differ by build.
- Earlier local checks used the unchanged Stage 09 image. Matched compiled HTML, CSS and JS bytes to the rebuilt frontend after the tooling update. The independent 36-response matrix across 12 cases passed, including restart, 200/429 and health. Cross-browser checks used this local app and isolated test server. The rebuilt production image also served the real Chromium journeys. The test-only failure cases run in their separate API.

### Commands and observed results

From the repository root, local commands are grouped by purpose. The [workflow](../.github/workflows/ci.yml) records exact hosted invocations with the two enforced Docker profiles. Local test-only WebKit libraries were extracted from signed Debian package indexes into a workspace directory. No machine-wide installation was required.

```bash
make setup-backend lint-backend test
.venv/bin/python -m pip check
make setup-frontend lint-frontend test-frontend typecheck build
.venv/bin/python scripts/export_openapi.py --check
make api-contract
git diff --exit-code --stat -- docs/openapi.json frontend/src/api/schema.d.ts
/workspace/tools/actionlint -shellcheck='' .github/workflows/ci.yml
python -c "import json,yaml,jsonschema;jsonschema.validate(yaml.safe_load(open('render.yaml')),json.load(open('/workspace/stage10/render-schema.json')))"
.venv/bin/python scripts/verify_integration.py --base-url http://127.0.0.1:10001 --container aquacompute-stage10 --samples 3 --verify-restart --output /workspace/stage10/integration.json
docker build --platform linux/amd64 --no-cache --pull --secret id=proxy_ca,src=/etc/ssl/certs/ca-certificates.crt -t aquacompute:stage10 .
.venv/bin/python scripts/smoke_container.py --image aquacompute:stage10 --name aquacompute-stage10-final --port 10001 --keep-running --output /workspace/stage10/final-container.json
PLAYWRIGHT_CHROMIUM_EXECUTABLE=/usr/bin/chromium AQUACOMPUTE_TEST_URL=http://127.0.0.1:10001 make test-browser test-integration
```

Local recheck passed 344 backend tests (23.56 s, one Starlette/httpx deprecation warning), 61 frontend tests (15.34 s), lint, type checks, build, schema and contract checks. Equivalent cross-browser commands in `frontend/` with the Playwright executable for each engine, first Firefox and then WebKit, were `node_modules/.bin/playwright test --config playwright.config.ts --browser="$name"` and `node_modules/.bin/playwright test --config playwright.integration.config.ts --browser="$name" --grep 'complete reproducible user journey'` with separate output directories. Firefox passed 6 + 3 (40.4 s and 37.9 s). WebKit passed 6 + 3 (31.2 s and 31.7 s).

Security commands included `npm --prefix frontend audit --json`, `uvx pip-audit --strict --disable-pip --no-deps -r backend/requirements-dev.txt -f json` and `uvx bandit -r backend/app -f json`. No known npm or Python advisories. One LOW B311 for synthetic random generation. Gitleaks 8.30.1 `git --log-opts='--all --full-history' --redact=100` and `dir --max-archive-depth=3 --redact=100 .` supplemented manual metadata and decoded blob checks. The baseline history patch scan covered 19 non-merge commits. The separate scan covered every unique blob reachable through `git rev-list --objects --all` including gzipped reports. All eight archive alerts were public key fingerprints. No finding was suppressed.

RT-01 MEDIUM and residual RT-05 LOW stay documented. RT-06 LOW and personal commit attribution require owner review before public publication. No public release, billing or license authorization. Revisit `prompts/10_RELEASE_AUDIT.md` with the owner-approved live service to verify REL-01. Only after successful launch consider `prompts/11_POST_LAUNCH.md`. Stop here.

## Phase 09 — 2026-12-17 UTC

- PR #9 merged. Verified head 426f6d0 ancestry and matching tree at origin/main 7e849ec, then fast-forwarded clean main before branching. Historical Phase 08 branch and draft descriptions below refer to earlier observations.
- Hardened both Python locks, Makefile, Docker install and inventory parser/tests. CI verifies the pinned base publisher and exercises scripts/probe_deployment.py. Dockerfile disables URL access logs. render.yaml selects manual service updates from main. Updated owner guide, README, architecture and plan.
- Local `make setup-backend lint-backend test` passed, 344 tests with one deprecation warning. `make api-contract` produced no drift. `make lint-frontend test-frontend typecheck build test-browser test-integration` passed, 61 frontend and 6 + 18 Chromium checks. See [exact commands](RENDER_READINESS.md#local-verification) for environment, clean build, scan, schema and smoke invocations.
- Local Docker driver could not enforce limits. Hosted verification covered both the prior 0.5 CPU regression profile and a separate 0.1 CPU / 512 MB / zero swap test. Launch to healthy 5.632 s, matrix peak 101,875,712 bytes, busy 429, health 111 ms, graceful drain and restart replay passed. Both image inventories passed, all severities zero.
- RT-01 MEDIUM numerical limit preserved. RT-05 LOW mitigated for wheel hashes and Python base identity, remaining publisher trust disclosed. RT-06 LOW private source and absent license require owner decisions before open-source claims. Live health, registry access, billing, wake behavior and actual Render performance NOT_VERIFIED. No external deployment or public release.
- Next only on request, `prompts/10_RELEASE_AUDIT.md`.

## Phase 08 — 2026-12-16: adversarial scientific/software review

- Safely fetched latest main `d720fc4278d3ccfad78e1fa6b32412297e98d2a6`, independently
  confirmed merged PR #8 and its final security head47989df/tree equivalence.
  Clean work preserved; created `stage08-adversarial-review` from updated main.
- Read the required specifications/reports/source/tests and complete prompt08.
  Added seven hand/Decimal/exhaustive minimal counterexamples, without changing
  accounting, policy, synthetic input, API schema, dependencies or frontend.
- Confirmed thirstier locality, direct/grid-water reversal, equal-count/different-ID
  suppression, selected-subset bias and worse equal-workload greedy outcomes.
  Extreme weight-ratio underflow is reproduced/disclosed, not silently changed.
- Independently verified30 preserved security manifest files, raw OS/Python
  inventories and source identity; no excluded advisory class or hidden metadata
  found. Fresh hosted scan is pending; no vulnerability-free guarantee.
- Local:340 backend /22.96s,61 frontend /18.93s,6+18 Docker browser journeys
  /39.1s+1.4min, lint/types/build/contracts/dependency consistency pass. Audits:
  zero known pip/npm advisories; one intentional LOW Bandit simulation RNG.
  No existing tests removed, skipped or weakened.
- Added bounded independent resource observer/CI step for20 maximum replays,
  eight slow readers, subsequent recovery and actual total-cgroup memory.
  Local inherited cgroups cannot establish .5CPU/512MiB/no-swap enforcement.
  Hosted run49908401801 passed both jobs:340 tests on each interpreter,61 frontend,
  24 browser and actual clean Docker/scan/recovery. Trivy0.77.0/current DB covers
  35 OS/all14 locked Python packages, zero findings at every severity. New probe
  enforces .5CPU/512MiB/no swap:20 identical maximum replays (median1,322.36ms),
  eight slow readers/recovery; charged current-cgroup peak106.875MiB, no OOM/limit
  events, FDs return to7. Raw source/artifact/checksum evidence is retained.
- Corrected effective-weight experiment identity and stale current PR #8 status;
  retained historical QA/recovery evidence. Detailed severities, reproducers,
  scientific/UX/supply-chain limits are in RED_TEAM_REPORT.md.
- Public-source/license decision remains an owner prerequisite. No visibility
  change, merge, Render deployment, Stage09 or later work performed.
- Gate PASS for Stage08 review, not public release. Recorded higher hosted warm
  latencies (+5.87–69.19% versus previous hosted observations) without attributing
  them to a code regression; source/runtime/build inputs are unchanged. Current
  cgroup peak does not cover earlier restarted matrix cases; RSS is separate.
- Draft PR #9 targets main and remains draft for the public-source/license
  prerequisite. Exact next prompt: `prompts/09_RENDER_READINESS.md`, only on
  invocation. No Stage09, merge or deployment performed.

## Focused Stage 07 security recovery — 2026-12-16: PASS

- Continue `stage07-verification` / existing draft PR #8 targeting main, starting
  at a7938c1. Preserved all original fixes, tests, dependency locks, prompts and
  QA evidence. Executed only the security recovery in `12_FIX_AND_REVERIFY.md`.
- Original inherited Debian runtime: 53 HIGH entries /13 IDs. Clean rebuild
  reproduced obsolete shadow pins; stable Debian still lacks fixes for eleven
  IDs. Replaced runtime with digest-pinned maintained Wolfi/glibc Python image.
  Patched/replaced ten IDs; ACL, systemd and Perl package families are absent.
- Final local image 9afbe4f2... /82,639,229 bytes; hosted image 305a3995....
  Trivy 0.77.0 scans cover 35 OS and all 14 exact locked Python distributions:
  **0 CRITICAL/HIGH/MEDIUM/LOW/UNKNOWN**. Hosted DB updated Dec 16 19:08 UTC;
  complete current scans, versions and individual dispositions are preserved.
- Production vendor Python 3.15.3_git20261211 and unchanged pins pass 333 tests;
  development Python 3.12 passes 333 too. Original 322 assertions are preserved;
  11 new cases enforce a fail-closed, coverage-checked image gate. Compatibility
  fixes preserve malformed-path JSON 404s and exact API v1 descriptions across
  interpreters. No formula, input, policy, fairness rule or frontend source changed.
- Local checks: backend 333 /16.82 s, production 333 /13.28 s, frontend 61 /27.24 s,
  browser 6 /41.0 s +18 /1.5 min; lint/types/build/contract/audits/actionlint pass.
  Bandit retains only intentional LOW B311 simulation RNG, no suppression.
- Hosted run 49897173930 (private archive)
  passed both jobs on ecac515. Backend 333 /5.40 s; production 333 /4.36 s;
  frontend 61 /5.66 s; browser 6 /18.8 s +18 /40.8 s. Actual clean Docker build,
  own latest scan, UID 10001/read-only/one-worker/static/API/PORT/replay all pass.
- Initial CI attempts failed before container tests with Docker Hub 429 then 401;
  preserved both failures/unexecuted checks. Job-local anonymous client config
  resolved pulls without changing existing credentials/accounts or thresholds.
- Hosted kernel enforces **.5 CPU /512 MiB /zero swap** (50000/100000, 536870912, 0).
  All 48 comparisons exactly match Stage 06/07 scientific fingerprints. Warm
  medians **21.86–29.52 /97.01–151.92 /889.35–973.30 ms** for 50/300/2,000 jobs.
  Highest process HWM **109.76 MiB**, largest response **3,593,021 bytes**.
- Observed memory increase **11.65 MiB /11.88%** from prior hosted maximum is
  documented and within the tested cap; lower sampled latency is not a proven
  code/production speedup. Process RSS is not total-container memory. Local
  rootless flags still do not verify cgroups. No actual Render claim.
- Live hosted slow-body 408 /5,002.01 ms; healthy during receive; caller disconnect
  retains 429 until worker completes; recovery/restart exact replay and concurrent
  200+429/healthy API pass. Default PORT=10000 and injected 10001 both work.
- [SECURITY_REMEDIATION.md](SECURITY_REMEDIATION.md) contains complete commands,
  severity counts, all original HIGH versions/fixes, performance table and limits.
  security/2026-12-16/MANIFEST.json (private archive) preserves
  checksum-verified raw scans/artifacts; historical QA_* files remain unchanged.
- **Gate PASS for Stage 07**, not a release or deployment approval. Known limits:
  digest/rolling-vendor maintenance, increased RSS, un-hashed Python wheel pins,
  only tested linux/amd64, manual/cross-browser/soak and actual Render/Blueprint /
  public-source/license gates. Zero known scanner findings is not a universal
  vulnerability-free claim. PR #8 stays draft; no merge/deployment/Stage 08.
- Exact next prompt: `prompts/08_ADVERSARIAL_REVIEW.md`, only on explicit invocation.

## Phase 07 — 2026-11-29: adversarial QA (blocked security gate)

- **Gate: FAIL**, despite passing local application regressions. The final image
  retains 53 scanner HIGH package/advisory entries representing 13 distinct IDs
  with no fixed Debian package version reported. No remote exploit is asserted;
  applicability/patching is unresolved, not waived. Stage 08 was not invoked.
- Safe source sync: clean fresh clone of main
  `f9f8082800346a39de1c1b8e1c169145dead737b`, confirmed by GitHub and `git ls-remote`;
  merged PR #7's `0899d46...` head is an ancestor. New `stage07-verification`
  branch starts from updated origin/main; delivery PR targets main. All prior
  specifications, prompts, tests and Git history preserved.
- Read the complete required specifications/status/plan/API/Stage 06 report and
  Stage 07 prompt, then audited actual code independently of prior PASS reports.
  README's 60-minute/stress description contradicted the authoritative generator
  ([0,120] minutes; three WUE proxies ×1.5); fixed prose, not scientific inputs.
- Fixed malformed static-path 500s and SPA index-symlink containment; strengthened
  aggregation against fabricated over-capacity/incorrect-latency records and
  client validation against internally contradictory parameters/trace metadata.
  Original tests/assertions and all valid scientific results remain unchanged.
- Added 71 backend cases: Decimal/analytic hand reference, 25 generated ledger /
  rank/conservation/replay cases, one-ULP releases, forged records and malformed /
  extreme HTTP inputs. Added 8 frontend and 3 browser cases. No new algorithm,
  dataset, product feature or layout/color redesign. Only Ruff 0.17.6 was added
  as a pinned dev dependency; previous Python/frontend pins remain unchanged.
- `make test`: **322 passed**, one inherited warning, 18.73 s.
  `npm --prefix frontend test`: **61 passed /5 files**, 8.20 s. Backend/frontend
  lint, TypeScript, production build, OpenAPI check/regeneration/drift and
  actionlint: **PASS**. No Python static type-checker is configured/claimed.
- Final patched Docker image browser suites: **6 passed /32.3 s** and
  **18 passed /1.4 min**, including desktop/tablet/mobile/320px, keyboard, reduced
  motion, axe, all details/filters/paging, real metrics/downloads, prior-run
  preservation, retries and zero/negative/nonparity/infeasible/empty states.
  Seven adversarial/failure cases remain in the isolated real-engine test API.
- Final image `sha256:d59b54f1979bb41e574e8f0c4f095e9a1dd8c08df6d1cdb4710c56f81fa0b59e`
  built and ran actual HTTP/static/SPA/PORT/restart checks. UID 10001, one worker,
  read-only filesystem, no Node/pip/build CA. Requested .5 CPU/512 MiB flags were
  accepted locally, but kernel exposed inherited 2-CPU/8-GiB parent values and
  no cgroup driver; per-container enforcement is **NOT_VERIFIED**, not inferred.
- Forty-eight real cold/warm comparisons (all presets, 50/300/2,000 jobs, all
  policies/50 previews) pass scientific audits and exactly match Stage 06
  scientific fingerprints. Warm medians across presets: **51.22–55.63 ms**,
  **184.30–275.12 ms**, **1,192.70–1,614.85 ms**. Highest process VmHWM **98.44 MiB**;
  largest wire response **3,593,022 bytes**. These are local observations.
- Historical +25.93% /+55.17% outliers were investigated with serial alternating
  base/candidate requests on the same interpreter/dependencies/host. Six measured
  pairs per case retained identical science; median HTTP ratios 1.099 /0.890 /
  1.023. The largest historical difference was not reproduced; no speed benefit
  or production/regression guarantee inferred from these short noisy samples.
- Actual slow-body **408 after 5,011.82 ms**, health **200 /3.01 ms** during receive;
  disconnected client holds permit (**429**) then recovers; conflicting lengths
  get transport 400; restart replays exactly; maximum concurrency gives **200 +
  429**, health **200**. Cooperative compute budgets remain unchanged.
- pip-audit (23 app/dev packages) and npm audit: no known advisories in those
  feeds. Bandit: one LOW intentional simulation RNG finding, not suppressed.
  Trivy initially reported 235 entries, including 54 HIGH. Applied verified
  zstd/shadow security package pins, pinned the audited runtime base and removed
  build-only pip: nine package/advisory instances cleared. Final scan still has
  **226 OS entries: 53 HIGH, 79 MEDIUM, 81 LOW, 13 UNKNOWN**. No available reported
  fixed versions remain. This does not establish that each is remotely exploitable.
- Added read-only-token/full-SHA-pinned GitHub Actions for tests/lint/types/API
  drift/build/browser and a separate container job requiring actual kernel
  .5 CPU/512 MiB enforcement before measurements. Hosted run
  46237770752 (private archive)
  passed both jobs, including 322 backend /61 frontend /24 browser checks and
  48 actual container comparisons. Kernel .5 CPU/512 MiB/zero-swap enforcement
  is VERIFIED on that runner; local enforcement remains NOT_VERIFIED.
- Hosted maximum-workload warm medians **1,388.04–1,549.43 ms**, process VmHWM
  **98.11 MiB**, largest wire response **3,593,022 bytes**. Slow-body 408, retained
  permit/recovery, restart/replay, maximum 200+429 and responsive health passed
  under those constraints. Controlled CI observations, not Render/load claims.
- Implementation commit `03714816bb6a6aa053f3a4922da746c872de7eb6`,
  draft PR #8 (private archive) targets main. CI tested
  PR merge `31428a6aef1711004c134899ae2ec826cdf8211c`, whose fetched tree equals
  the implementation tree exactly. This evidence follow-up preserves downloaded
  JSON beyond hosted artifact retention; draft status reflects the open gate.
- Reproducible findings, exact commands, failures, numerical checks, risk severity
  and limits: [QA_REPORT.md](QA_REPORT.md). Raw evidence:
  QA_BENCHMARK.json (private archive), QA_PERFORMANCE_COMPARISON.json (private archive),
  QA_CONTAINER.json (private archive), QA_RELIABILITY.json (private archive),
  QA_DEPENDENCIES.json (private archive), QA_IMAGE_AUDIT.json (private archive).
  Hosted job outcomes and checksum-verified artifacts:
  QA_HOSTED_CI.json (private archive), QA_HOSTED_CONTAINER.json (private archive),
  QA_HOSTED_BENCHMARK.json (private archive), QA_HOSTED_RELIABILITY.json (private archive).
- Remaining: high image advisory resolution; actual Render/public deployment and
  current plan/schema; constrained production/load and full assistive-technology /
  cross-browser checks. No runtime external service or account setting changed.
- Exact next action: `prompts/12_FIX_AND_REVERIFY.md` for remaining image advisories,
  then repeat Stage 07 before `prompts/08_ADVERSARIAL_REVIEW.md`.

## Phase 06 — 2026-11-17: full-stack integration

- **Gate: PASS** for Stage 06 only. Exact next prompt:
  `prompts/07_VERIFICATION.md`; Stage 07 has not been invoked.
- Safe sync: clean Stage 05 work and merged PR #6 verified against latest GitHub
  main `9990b660a1fb38fa3440d5bd67f0f1e37d9b3967`, with the same tree as local
  `8a220c00111420c9791100ff5ba8a92311d77bf2`. Imported/verified the signed merge
  object, fast-forwarded main, then created `stage06-integration` from it. Prior
  files, refs and history preserved; delivery PR targets main.
- Read all user-required specifications, Stage 04 contract/generated types,
  Stage 05 UX documentation and complete Stage 06 prompt. No unresolved contract
  conflict. Arbitrary fixtures remain test-only because the public API accepts
  four bounded presets. JSON remains the full archive; documented flat CSV is
  permitted by the prompt and is reconciled exhaustively, not silently replaced.
- Added actual HTTP immutable-input/fresh-engine proofs (four preset cases),
  fifteen production/browser integration checks, independent CSV/accounting
  audits and a bounded live resource/lifecycle verifier. TypeScript now checks
  browser sources too. Original Stage 02–05 assertions and production scientific,
  scheduler, API and dashboard code/dependencies are unchanged.
- Fixed stale README claims; completed architecture, equations, assumptions,
  policy/fairness definitions, download columns/limits, setup and demo. Docker
  establishes its final working directory earlier to avoid a redundant VFS
  filesystem copy, preserving non-root paths and one-worker execution.
- Initial local builds exhausted the shared VFS disk; recovered disposable
  build cache/obsolete image tags while preserving Stage 05 image and Git work.
  New test-harness trace overhead, an ambiguous Reset selector and startup
  readiness race were corrected; affected checks reran. No production model/API/
  dashboard defect requiring changed behavior was found.
- Commands and evidence: [INTEGRATION_REPORT.md](INTEGRATION_REPORT.md) contains
  every exact command, actual results, scope decisions, defects and limitations.
  Raw 36-request observations: [INTEGRATION_METRICS.json](INTEGRATION_METRICS.json).
  Actual focused browser observation:
  [INTEGRATION_BROWSER_OBSERVATION.json](INTEGRATION_BROWSER_OBSERVATION.json).
- `make test`: **251 passed**, 10.41 s, one pre-existing Starlette/httpx warning.
  `npm --prefix frontend test`: **53 passed**, 4 files, 18.43 s.
  Frontend lint, TypeScript, Vite build and integration-source oxlint: **PASS**.
  Ruff E4/E7/E9/F checks: **PASS**; no configured Python static type-checker.
  `make api-contract` regeneration + Git drift check: **PASS**, no wire/type drift.
- Browser production Docker target: **15 integration checks passed in 1.0 min**;
  preserved **6 Stage 05 checks passed in 37.6 s**, including 320 px. Desktop /
  tablet / mobile, keyboard, reduced motion, axe, actual comparisons, repeated /
  changed / draft runs, facility/job inspection, methodology, JSON/CSV, invalid /
  loading / offline / safe-failure / empty / zero / negative / unequal-ID cases
  verified. Adversarial fixtures run only in a separate real-engine test server.
- Docker build **PASS**: image
  `sha256:b67af34055673eeb3793e92bd121daa40544783b47da702ddf3413e51e2c7772`,
  136,554,877 bytes. Actual non-root UID 10001 / one worker / read-only filesystem /
  injected PORT=10001; root/assets/API/SPA/JSON 404s and restart replay **PASS**.
- Local measurements: four presets × 50/300/2,000 jobs × three samples, all three
  policies and 50 previews. All **36 passed** live contract, replay, units,
  accounting, capacity/eligibility/timeline and strict-parity audits. Across
  presets median HTTP times were **46.58–51.19 ms / 186.49–218.48 ms /
  1,040.68–1,142.91 ms** respectively. Largest wire response **3,593,022 bytes**;
  highest cumulative process VmHWM **99.43 MiB**. These are local observations,
  not constrained-container/Render measurements. No CPU/RAM ceiling was enforced.
- Separate maximum browser run: full JSON/6,000-row CSV reconciliation, observed
  action-to-ready **2,174.48 ms** including automation; JS heap snapshot 9,022,968
  bytes used (not RSS/peak); JSON 4,968,887 / CSV 6,342,797 bytes. Indented/repeated
  export metadata can exceed compact API wire size. Downloads retain full rows.
- Actual restart preserved complete scientific output excluding timing. Concurrent
  maximum requests returned **200 and 429**, with health **200**. Cooperative
  limits/admission remain unchanged. No misleading nonparity savings or missing
  matched-subset caveat was observed.
- Remaining: no live URL/Render deployment, current Blueprint/Free-plan validation,
  enforced-instance resource test, full assistive-technology/cross-browser/load/
  security/independent scientific audit. Synthetic constants, no-queue assumptions
  and shared-subset bias remain explicit. No critical/high integration blocker;
  later release gates are not passed by this local integration result.

## Stage 00 repository inspection (historical)

- Root `README.md`: only `# aquacompute`.
- `aquacompute-codex-starter/`: effective project root; seven top-level Markdown
  guides, ten `docs/` specifications, fourteen staged prompts, two `harness/`
  documents, Dockerfile and Render Blueprint (34 files).
- No `backend/`, `frontend/`, tests, dependency manifests/locks, CI, compiled
  assets, facility data or executable simulation exists in this snapshot.
- `.gitignore`, `.dockerignore`, `.env.example` are mentioned by the kit but absent.
- All seven user-required documents were read in full under the nested project
  root, along with every other tracked file. There is only one AGENTS.md.
- Existing application functionality: none verified. Docker is a template only.

## Implementation plan and milestone dependencies

See [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) for file-by-file stages 01–10,
every acceptance ID, planned commands, and the additional product/model gates.
The original tables retain planned coverage; dated evidence below records which
checks have actually executed. A planned test name alone is not a passed test.

| Milestone | Dependency | Completion criterion |
| --- | --- | --- |
| M1 Foundation (01) | Stage 00 plan | Resolve repository layout; health/static serving, pinned installs, TS build and Docker smoke |
| M2 Model (02) | M1 imports/tests | Immutable synthetic inputs, correct units, event capacity and conservation tests |
| M3 Policies (03) | M2 | Deterministic independent schedules, strict parity and matched-job tests |
| M4 API (04) | M3 | Typed real outputs, finite/strict validation, resource bounds and safe errors |
| M5 Dashboard (05) | M4 contract | Real API controls/charts/inspector/methodology/exports, accessible states |
| M6 Integrated demo (06) | M5 | Reproducible end-to-end run, reconciled exports, truthful README |
| M7 QA (07) | M6 | Independent regression/a11y/security/resource evidence; no high defects |
| M8 Skeptical review (08) | M7 | Counterexample fixtures and scientific claims audited |
| M9 Deployment artifact (09) | M8 | Actual image/HTTP/PORT checks and current Render schema/terms review |
| M10 Release (10) | M9 | Evidence-based LOCAL_READY_NOT_DEPLOYED or PUBLIC_DEMO_VERIFIED |

## Chosen MVP and scope boundary

Include Python 3.12+/FastAPI/Pydantic, React/TypeScript/Vite with simple CSS;
one dashboard; eight fictional regions (Dallas, Austin, Northern Virginia,
Portland, Phoenix, Chicago, Atlanta, San Jose); four real synthetic presets
(`typical`, `heatwave`, `scarcity`, `capacity`); seed and 50–2,000 job controls
(default 42 and 300); online no-queue scheduling; direct/indirect water,
energy, carbon, modeled cost, throughput, latency and deadline outcomes;
decision explanations; JSON/CSV export; methodology and visible synthetic labels.

Omit optional indirect-water toggle, optional capacity/latency sliders and scatter
plot. Water-aware optimizes total direct + indirect modeled liters. Use a facility
diagram instead of paid map tiles. Omit seven-page suite, accounts, auth,
persistence, database, workers, real jobs/hardware/telemetry/weather APIs,
calibrated facility data, queues/retries/migration/preemption, ML, Pareto or
multi-objective research beyond the user-requested greedy policy, batch research UI, uncertainty bands, stress-weighted
optimization, benchmark traces, 10,000-job runs and Raspberry Pi integration.
Revisit only after the public launch audit via stage 11. Do not add features
to make the water-aware policy look favorable.

Stage 03 scope override: the user explicitly requested normalized multi-objective
scheduling now. Its backend greedy water/carbon/cost/latency policy is included;
Pareto research, API and UI remain deferred. GOALS/PLANS/PRODUCT_SPEC and
MODEL_SPEC section 10 record this limited override of the original non-goal.

## Quantitative design decisions

- Frozen dataclasses for Facility, Job and Scenario, tuple collections and
  immutable eligible-site IDs; strict finite/unit/range validation before use.
  Separate mutable schedule state per policy. One local RNG generates inputs
  once; stable `(arrival_min, job_id)` and facility-ID ordering. Versioned fixture
  plus canonical SHA-256 of all scientific inputs; exclude server timing.
- Per-site min-heap of `(completion_min, job_id, slots)` and occupied-slot counter.
  Release all completions `<= arrival`, then evaluate eligibility, capacity,
  modeled latency and `arrival + duration + latency_ms/60000 <= deadline`.
  Admit immediately or reject; reserve until predicted completion; never queue.
  Independent tests sweep interval events with completions before arrivals.
- Baseline ranks by `(latency, facility_id)`; greedy water policy by
  `(E_IT*WUE + E_IT*PUE*GWI, latency, facility_id)`. Same input snapshot and
  feasibility function, independent occupancy. No future-job information.
- Per-job record: ID, accepted/rejected, selected site or null, predicted
  completion/latency or null, failure/choice reasons, IT/facility kWh,
  direct/indirect/total L, kg CO2e and modeled USD. Rejected resource metrics
  are zero. Aggregate only actual records; latency averages use accepted jobs
  and are null when none. With no horizon or cancellations, every accepted job
  completes at its predicted time; report deadline checks without implying queues.
- Strict parity compares accepted ID sets, not counts. Matched totals use their
  exact intersection under each policy's own assignments; disclose selection bias.
  Nonparity => null unqualified total-change headline, throughput warning;
  matched change only with shared-job label. Zero baseline => percentage null;
  negative differences retained. Per-served-IT-kWh ratio is null if denominator zero.

### Hand calculation (invented arithmetic fixture, not a facility measurement)

For one accepted job with 2 IT kWh, PUE 1.5, WUE 0.4 L/IT kWh,
GWI 0.2 L/facility kWh, CI 0.3 kg CO2e/facility kWh, price $0.1/facility kWh:
facility energy = 3 kWh; direct = 0.8 L; indirect = 0.6 L; total = 1.4 L;
carbon = 0.9 kg CO2e; modeled electricity cost = $0.30.
Multiplying direct water by PUE would be wrong. Zero WUE still allows grid water.
This is a manual equation check, not an executed application test.

## Inconsistencies, missing contracts and resolutions

| ID / severity | Finding | Minimal consistent resolution / owner / gate |
| --- | --- | --- |
| C1 High packaging | Kit uploaded as outer directory, contrary to START_HERE; root README is a placeholder; Blueprint assumes root Dockerfile | Stage 01 normalize kit contents to repository root, replacing only placeholder README, preserving all kit files/history. Add missing ignore/env files. Until then commands run inside nested directory. No files moved in stage 00. Blocks deployment, not planning. |
| C2 Medium semantics | MODEL says same feasible candidates but admits divergent future availability | Same eligibility/capacity/latency/deadline rules, independent state means actual candidate sets can differ. Document explicitly in stage 03 tests and model clarification; never force identical capacity state. |
| C3 Medium API | API says example null placeholders are not final acceptable values, while MODEL requires N/A in nonparity/zero cases | Computable parity/count/totals are real values; only mathematically undefined or disallowed percentages/empty means are nullable with reason. MODEL wins; update schemas/docs/types together in 04. |
| C4 Medium export | API permits sampled decisions but totals must reconcile and exports reproduce selected run | Return compact complete input/job outcome rows (at most 2,000 jobs/policy), plus at most 50 detailed decision traces/policy. Client exports complete rows plus metadata; disclose trace sampling. No server storage or extra export regeneration. Budget and validate size in 04/07. |
| C5 Medium parameters | Seed range, distributions, scenario transformations, finite upper ranges, deadline/latency summaries not fully specified | Seed strict integer 0..2^32-1 (reject bool/coercion); stage 02 documents bounded generator ranges and versioned transforms; accepted/rejected/deadline feasibility counts and accepted latency mean/p95/max. Version quantile definition. Tests before UI. |
| C6 Medium scarcity | Preset name risks conflating stress weighting with physical liters | Use explicit synthetic change to on-site consumptive-intensity proxy, not a stress multiplier on liters; disclose premise and exact changed assumptions. Heatwave changes documented PUE/WUE, capacity changes slot limits. Stage 02 fixture tests prove effects, no savings target. |
| C7 Medium resources | Specs require bounded work but not concrete limits or concurrency/timeouts | Start with 16 KiB request cap, hard 2,000 jobs, one active comparison, no waiting queue (429 + Retry-After), 10 s cooperative compute budget, 4 MiB response budget. Enforce before/during work and benchmark; cannot rely on browser abort cancelling a thread. These are proposed caps, not measured capacity claims. |
| C8 Low reproducibility | Timing differs despite deterministic response rule | Hash/compare scientific inputs/results only; exclude wall-clock timings. Canonical ordering, finite JSON, explicit schema/model/scenario versions. |
| C9 Medium sources | Render guide claims reviewed 2026-11-07; source links not checked this stage | Treat 512 MB/0.1 CPU/idle timing as documented design assumptions, not independently current facts. Stage 09 checks official terms/schema; stage 10 checks actual URL. |

No unresolved mathematical contradiction blocks stage 01. C1 must be fixed before
its foundation gate; C2–C8 must be reflected in implementation and tests before
their relevant gates. Record material decisions in docs/DECISIONS.md when implemented.

## Single-service Render assessment

Historical Stage 00 design assessment follows; actual Stage 01/04/05 local
container checks are recorded in the dated evidence log. Render remains unverified.
Node 22 builds assets
only; Python runtime uses one Uvicorn worker, `0.0.0.0:${PORT:-10000}`. FastAPI
serves compiled `backend/app/static/` and same-origin `/api`; this avoids a second
Node process, CORS setup, paid services and duplicated wake-up paths. API misses
remain JSON 404; SPA fallback cannot swallow `/api/*` or missing asset requests.

Docker COPY contract requires stage 01 to create frontend/package.json,
frontend/package-lock.json, build script producing frontend/dist, and
backend/requirements.txt plus backend/app/main.py. None currently exists.
After root normalization, the existing relative Docker and Blueprint paths align.
Stage 01 creates `.dockerignore` to exclude Git, env secrets, virtualenvs,
node_modules, local dist, caches and temporary outputs while allowing source/locks.

O(2 * jobs * 8 + jobs log jobs) scheduling with bounded trace records should be
small enough to evaluate, not a memory/performance guarantee. Avoid pandas,
SciPy, ML packages, background services, runtime external calls and filesystem
persistence. Run bounded simulation off the async health/static path with a
single admitted compute task, release the limiter on every exit, and check a
monotonic deadline inside compute loops. Benchmark 300/2,000 jobs, peak RSS,
response size, busy requests and restart; optimize or fail the gate if budget is
unsafe. Cold starts may occur before the SPA loads: in-app loading cannot mask
host wake-up. Explain this in README; measure the actual service before speed claims.

## Scientific and operational risk register

| Risk / severity | Prevention and verification owner |
| --- | --- |
| High: WUE/PUE double counting; withdrawal mistaken for consumption | WUE is synthetic on-site consumptive proxy per IT kWh; grid consumption per facility kWh. SCI-01/06/07; methodology and source-boundary audit 02/08. |
| High: lower throughput marketed as water savings | Accepted ID set parity, exact intersection, null headline, throughput and energy served alongside water. SCI-08 and UI/export counterexamples 03–08. |
| High: greedy choices mistaken for global optimality or real-world benefit | Per-arrival objective only; no guaranteed reduction, foresight or calibration. Negative/equal outcomes and independent oracle; stage 08 audit. |
| High: capacity/deadline errors or cross-policy mutation | Frozen snapshots, separate heaps, exact-release and conversion boundary fixtures 02/03. |
| Medium: synthetic constants hide uncertainty and site/AI workload realism | Version all assumptions; no idle energy, network energy, embodied water, rebound, congestion or heterogeneous hardware effects; no geographic facility attribution. Document exclusion everywhere. |
| Medium: sample/seed bias or matched-set bias | Default seed is not tuned; controls allow reruns; matched comparison conditional on shared jobs only. No population/statistical claims from one seed. Batch inference deferred. |
| High operational: public requests overwhelm limited CPU/RAM | Strict size/count/concurrency/time caps, lean dependencies, bounded traces, upper-bound and simultaneous-request measurement 04/07/09. |
| Medium: ephemeral filesystem and cold starts undermine demo | Stateless operation; browser export; restart smoke, clear free-host expectations 06/09/10. |
| Medium: exports/rounding hide scientific discrepancies | Full compact job records and provenance, underlying precision retained, trace displayed KPI back to API/accounting; reconciliation 06/07. |

## Historical blockers and next action at the Stage 05 handoff

- No blocker to beginning stage 06 when explicitly invoked. The dashboard calls
  the existing API with real controls, results, facility/job inspection and
  downloads. Stage 06 integration review has not started. No measured savings,
  global optimality or public deployment are claimed.
- Release is blocked until stages 01–09 pass; public verification additionally
  requires the user's Render deployment and an actual URL. No URL is known.
- Stage 00 originally left local changes unpushed, following AGENTS.md:
  "Do not push commits ... without explicit user instruction." The subsequent
  user request explicitly authorizes committing and synchronizing this planning
  work for a pull request. See the preservation follow-up below.
- Exact next prompt from the normalized repository root:
  `prompts/06_INTEGRATION.md`. Do not execute Stage 06 automatically.

## Stage results

| Phase | Gate | Verification evidence | Blocking issue |
| --- | --- | --- | --- |
| 00 | PASS (planning only) | All 35 source files inspected; source hashes, requirement mapping and documentation scope checked | No planning blocker; packaging fix due in 01 |
| 01 | PASS (foundation only) | 12 tests; npm clean install/typecheck/build; Docker build/default+custom PORT/restart HTTP smoke; Chromium shell/proxy/error-state checks | Render deployment/schema/resource limits NOT_VERIFIED; simulation intentionally absent |
| 02 | PASS (model core only) | 141 backend tests; input identity across Python hash seeds; arithmetic/interval oracles; 2,000-job cases; isolated core lint and unchanged frontend TS/build | Policies, fairness comparisons, simulation API/UI and actual Render behavior remain future/unverified |
| 03 | PASS (library only) | 185 backend tests; independent score/interval oracles; counterexamples; canonical hash-seed reproducibility; backend lint, TS typecheck and frontend build | No HTTP/UI comparison or production-load/deployment verification |
| 04 | PASS (API only) | 247 tests; strict schemas, replay and parity integration, stream/output limits, concurrency/cancellation/deadline checks, generated OpenAPI/TS, lint and frontend build | Dashboard verification recorded in Stage 05; actual Render behavior remains unverified |
| 05 | PASS (dashboard only) | UX follow-up: 53 frontend tests, 6 API browser/axe checks, lint/type/build; original 247 backend tests and Docker/HTTP smoke preserved below | Stage 06 integration and full cross-browser/manual accessibility/production deployment audits remain open |
| 06 | PASS (local integration) | 251 backend /53 frontend /15 integration +6 browser; actual Docker, exports and 36 measured comparisons | Historical evidence above; Render unverified |
| 07 | PASS after security recovery | 333 backend on both interpreters /61 frontend /24 browser; current image scans zero; 48 enforced-profile scientific replays; SECURITY_REMEDIATION.md | No unresolved HIGH/CRITICAL; later review/deployment gates and documented maintenance/RSS limits remain |
| 08 | NOT_STARTED | None | None |
| 09 | NOT_STARTED | None | None |
| 10 | NOT_STARTED | None | None |

## Decisions and assumptions

- First public version is a reproducible **synthetic** simulator with three user-requested greedy schedulers, not a real-world savings claim.
- Single Docker Render service and no database for v1.
- All scientific model invariants are in `docs/MODEL_SPEC.md`.

## Open risks

- End-to-end deployment depends on real GitHub/Render connections and cannot be inferred from local tests.
- Render Free spins down and has limited compute; load testing must be bounded.

## Evidence log

### Stage 05 final UX follow-up — 2026-11-15

- User explicitly requests a minimal refinement on the existing Stage 05 branch
  and PR #6; Stage 06 is not invoked. Verified PR #6 is open, targets main and
  head matches clean local `089407b2ab2e8b191bb648f9ee9a13f446940549`.
- Comparison.tsx translates all eight known backend warning IDs, with a safe
  generic explanation for unfamiliar IDs. Exact original strings appear only
  in collapsed technical details and the unchanged full JSON export. They wrap
  when expanded. No API response object or scientific value is modified.
- Added a concise interpretation based on the API's parity flag, counts and
  signed water difference: unequal sets (including equal counts/different IDs),
  higher water, zero difference, no completed work and valid equal-workload lower
  modeled water. Synthetic/matched-subset caveats remain. Undefined headline
  copy now explicitly refers to the percentage, not an unavailable absolute value.
- TableScroll.tsx retains named keyboard-focusable scroll areas and shows a
  visible, associated swipe/scroll/arrow-key hint only when columns overflow.
  ResizeObserver handles responsive sizing and expanded chart tables; the
  existing table data, scrolling and panel layouts stay intact.
- Mobile secondary labels/help/table text raised from approximately 9–11 px to
  12–13 px. Existing layout/palette and numeric formatter unchanged. Fixed the
  missing space between the two introductory sentences on mobile. UX_SPEC records
  these limited presentation changes; no new control, chart, endpoint or stage.
- `npm --prefix frontend test`: **53 passed in 4 files, 7.15s**. Original cases
  retained; undefined-percentage label assertion updated for the clearer copy.
  Ten added cases cover scientific interpretations, hidden/revealed raw IDs,
  unknown IDs (including object-prototype names), unchanged input/export data and
  undefined zero-baseline percentages. Durations are test-run observations.
- `npm --prefix frontend run lint`: exit 0, no diagnostics.
  `npm --prefix frontend run typecheck`: exit 0.
  `npm --prefix frontend run build`: exit 0, 118 modules; JS 428.97 kB
  (125.52 kB gzip), CSS 25.81 kB (6.75 kB gzip), HTML 0.58 kB.
- `PLAYWRIGHT_CHROMIUM_EXECUTABLE=/usr/bin/chromium npm --prefix frontend run test:browser`:
  **6 passed in 32.6s**. All original desktop/tablet/mobile/reduced-motion/
  failure/export checks retained. Added actual mobile-overflow hints, native
  arrow-key horizontal scrolling, measured 12–13px secondary text, desktop
  no-hint-when-fitting, and a real default 300-job unequal-service case with
  raw-code disclosure. Tested 1440/834/390/320 px; zero page-width overflow and
  no browser errors. Existing initial/result axe checks plus expanded technical
  details scan detect zero violations in the tested WCAG tags.
- `PORT=10008 make serve` launched the fresh production build for screenshots.
  Actual Chromium captures saved outside the repository under
  `/workspace/work/aquacompute-ux-refinement/`: desktop overview/comparison/charts/
  facilities/decision and mobile overview/results/table. Default Typical/seed42/
  300-job results exactly equal pre-refinement captures after removing timing;
  both widths agree. Counts remain 284 vs 285, shared IDs 276, overall percentage
  null. No new savings/benchmark claims. Images inspected, not mockups.
- `git diff --check`: exit 0. Source audit preserves every prior file and verifies
  all 58 backend/scientific/API/generated/export/formatting/dependency paths
  byte-for-byte unchanged. No engine/scheduler/formula/schema/types/pins changed.
  Backend suite and Docker were not rerun for this presentation-only follow-up;
  previous Stage 05 results remain dated evidence, not a new container claim.
- Initial frontend lint noted an unnecessary effect dependency; removed it
  because the observer tracks the stable table DOM and resize events. Final
  checks pass; no tests or existing lint rules weakened. Browser runner still
  reports the inherited local NO_COLOR/FORCE_COLOR environment warning.
- Gate: PASS for the requested Stage 05 UX refinement. Remaining limits unchanged:
  synthetic assumptions, manual cross-browser/screen-reader audit and actual
  Render/production behavior are not verified. Current phase remains 05 complete;
  exact next stage is `prompts/06_INTEGRATION.md`, only on explicit invocation.

### Phase 05 — 2026-11-13: real frontend dashboard

- Synced safely to GitHub main `257ccb782e2351bd6a825449d0f023714383c76e`,
  including merged PR #5 / Stage 04 `df94c8699fecb2e983cd4541e93f2cb46fcfeb8d`.
  Clean prior checkout had the same tree. Imported the exact SHA-verified signed
  merge object, advanced local main/origin/main only as descendants and created
  `stage05-frontend` from main. Preserved every existing branch/file/history.
- Read AGENTS/GOALS/PLANS, product/model, full status/plan, API contract/generated
  declarations, complete Stage 05 prompt, UX, test plan and actual payload/tests.
  Contract resolution: baseline + water-aware are required and cannot be
  deselected. User's Stage 05 request now adds optional multi-objective UI/weights,
  superseding only the earlier backend-only deferral. No single-policy endpoint,
  indirect-water toggle, queue, new metric or optimization algorithm invented.

#### Implemented files and behavior

- Replaced the foundation shell with a responsive charcoal/teal research
  dashboard. Added Controls, Comparison, Charts, FacilityDiagram,
  DecisionInspector, Methodology and ExportButtons; api/types.ts aliases the
  generated declarations. App separates metadata/connection, editable draft,
  in-flight request, failed-request retry and last successful result.
- api/client.ts and validate.ts call only existing health/metadata/compare;
  Ajv uses the unchanged OpenAPI schemas, finite validation and fail-closed
  checks of complete job IDs, policy identity, shared IDs and strict parity.
  No accounting, scientific percentages or ranking is recomputed in UI code.
- Metadata drives defaults, presets and limits; job count slider/number, strict
  seed, optional third-policy checkbox, four finite nonnegative weights (not
  all zero), and 0..50 decision preview control map to actual request fields.
  Required pair stays selected. Duplicate submissions/inputs disabled while
  busy; loading has no fake percent. 20 s bootstrap / 30 s comparison abort
  bounds browser waiting; retry is manual and uses the exact failed request.
- Results retain their own seed/preset/hashes/parameters through edits/failures.
  Changed drafts request another run; errors explicitly label previous results.
  Reset clears data and restores server defaults; exports disabled pre-run.
- API water KPIs include direct/indirect/total L; metrics expose completed,
  accepted/rejected/generated counts, IT/facility kWh, kg CO2e, USD, mean/p95/max
  ms, deadline counts, completion-conditional compliance and all-generated-work
  service rate. Zero/negative/undefined changes are neutral. Unequal completed
  ID sets suppress overall changes; matched totals/change have selected-subset
  labels and bias caveats. Equal counts alone never establish parity.
- Actual stacked-water and served/rejected charts plus facility allocation bars
  have expandable text tables. Named focusable scrolling regions preserve
  keyboard access to wide tables. Policy colors remain consistent. Eight-node
  conceptual facility explorer shows actual scenario PUE/WUE/grid/carbon/price,
  slots and per-policy allocation, with explicit fictional provenance.
- All job outcomes are searchable/filterable with ten-row pagination. Candidate
  trace shows real feasibility failures, available slots, modeled latency and
  completion, hypothetical liters and per-policy score/explanation. Missing
  first-N previews are disclosed, never guessed. Methodology covers equations,
  boundaries, synthetic assumptions, greedy limits, scarcity and matched bias.
- export.ts preserves the complete response in JSON. CSV joins complete job/
  policy outcomes with raw parameters, units in headers, full numeric precision,
  chosen facility assumptions, versions/hashes/provenance, comparison basis and
  preview counts. Undefined is blank, never false zero. RFC 4180 quotes and
  spreadsheet-string protection tested. CSV omits full traces/unchosen input
  records; JSON is the full archival representation. No storage/rerun endpoint.
- Updated README, GOALS/product/UX/API/architecture/decisions and this plan/status;
  added pinned test/lint/schema-validation dependencies and Make aliases. Docker
  includes required schema/test-example inputs only in its Node build stage;
  Python-only non-root single-worker runtime remains unchanged in architecture.

#### Executed verification (actual outcomes)

- `make test`: **247 passed, 1 warning in 5.74s**. All Stage 02/03/04 tests
  unchanged. Existing Starlette/httpx deprecation warning remains unsuppressed.
- `npm --prefix frontend test`: **43 passed, 3 files**, last complete run 15.29s.
  Test duration is not a simulation benchmark. Covers metadata defaults, every
  control/request field, strict bounds/weights, no automatic simulation, busy,
  bootstrap/compare timeouts, 422/429/500/503/retry, malformed/inconsistent data,
  last-result preservation, reset, empty/all rejected, zero baseline, zero/
  negative differences, equal counts/different IDs, chart alternatives, actual
  facility/candidate fields, complete exports, precision and safe CSV quoting.
- Real test-only responses generated with
  `.venv/bin/python scripts/generate_ui_fixtures.py`: health/metadata and seven
  invented adversarial input cases use actual engine/policies/API projection.
  Capture timing is observational only. No fixture is a runtime dashboard input.
- `npm --prefix frontend run lint`: Oxlint 1.93.0, exit 0, no diagnostics.
  Automatic JSX transform and keyboard-scroll regions are explicitly configured;
  no inherited test/rule was weakened. `npm --prefix frontend run typecheck`:
  exit 0. `npm --prefix frontend run build`: exit 0, 117 modules, JS 426.15 kB
  (124.61 kB gzip), CSS 24.82 kB (6.54 kB gzip), HTML 0.58 kB. No CDN/fonts,
  heavyweight chart/map package or runtime external service. No Python static
  checker is configured or claimed; TypeScript includes new test/config files.
- `uvx ruff check --isolated --select E4,E7,E9,F backend scripts/generate_ui_fixtures.py`:
  all checks passed. New Python helper formatted with isolated Ruff.
  `.venv/bin/python scripts/export_openapi.py --check`: PASS, no contract drift.
- `PLAYWRIGHT_CHROMIUM_EXECUTABLE=/usr/bin/chromium npm --prefix frontend run test:browser`:
  **5 passed in 48.6s** against actual production FastAPI/static build. Desktop
  1440x1000, tablet 834x1112, mobile 390x844 and 320x740; all three selected
  policies, keyboard submit, actual request/response KPI equality, facility/job
  selection, chart data, full JSON download, CSV row completeness, safe failure/
  retry and reduced motion. Zero page errors; no page-width overflow, including
  expanded tables. Axe WCAG2A/AA + 2.1AA scans of initial and result states at
  all four widths: zero detected violations. This is bounded evidence, not a
  full manual screen-reader/cross-browser accessibility audit.
- Cross-check in browser: one accepted outcome's direct water equals IT kWh *
  selected site's WUE; facility kWh equals IT kWh * PUE; indirect water equals
  facility kWh * GWI (1e-12 tolerance). KPI text equals API totals rounded to
  two decimals. Fixture tests verify 2 IT kWh -> 3 facility kWh / 0.8 direct L /
  0.6 indirect L / 1.4 total L and selected candidate's actual 1.4 L record.
  These are arithmetic/model checks, never measured facility outcomes.
- Final Docker command:
  `docker build --secret id=proxy_ca,src=/etc/ssl/certs/ca-certificates.crt -t aquacompute:stage05-frontend .`:
  exit 0, image `sha256:967654cf4d291d888b7f30473a7788353a129a1ac0fe299777712bd5cb1d1c14`,
  136,546,733 bytes. Actual custom PORT=10007 container HTTP smoke passed;
  Chromium `/workspace/work/stage05-container.cjs` ran default seed42/300 jobs
  through the packaged UI, received both required policies, 8 facilities and
  300 complete outcomes/policy, with no page errors. No Render deployment claim.
- `git diff --check`: exit 0. Source retention audit: every prior path exists;
  all 53 backend/scientific/prompt/generated-contract/saved-example paths are
  byte-for-byte unchanged. No backend source, model formula, policy behavior,
  scientific test, endpoint, schema snapshot or generated declaration changed.

#### Findings, fixes and remaining limits

- Initial UI suite had two failures: the test capture omitted raw default
  weights while UI sent them explicitly, and the selected first rejected job
  still had a preview. Recaptured real requests with explicit weights; selected
  an actually unpreviewed job. Retained assertions and reran. Object-key order
  comparison was replaced with field-based configuration identity before final
  checks. Typed Blob mock corrected; lint catches and removes shadowed names.
- First browser run passed 4/5: opening chart tables expanded a 320px grid track.
  Set panel min-width:0; retained the overflow assertion and reran all widths.
  Visual inspection also corrected a floated legend/hidden baseline row, moved
  Run nearer the basic inputs, grouped job/seed fields, replaced unsupported
  decorative glyphs and made the skip link fully clipped until focus.
- First Docker attempt exhausted this environment's VFS disk while copying
  node_modules layers. Removed only unused build cache, retaining images/source;
  install+compile now runs after the source copies to avoid repeated large VFS
  snapshots. This trades dependency-layer reuse for a simpler bounded build.
  Retry passed. An early container smoke preceded startup and refused connection;
  bounded readiness polling followed by HTTP/UI smoke passed.
- Low known warnings: inherited Starlette/httpx deprecation; Playwright's local
  NO_COLOR/FORCE_COLOR environment warning. No unresolved high frontend defect
  found in executed checks. Manual screen-reader/other browser engines, full
  Stage 06 integration/replay/preset sweep, Stage 07 independent QA/CI/load and
  actual Render memory/CPU/plan/schema/public deployment remain NOT_VERIFIED.
- No global-optimality, real-world savings, calibrated facility, production speed
  or uncertainty claim. Synthetic assumptions, matched-subset bias, coarse
  latency and static intensities remain scientific limits. Browser abort is
  not hard server preemption; API cooperative deadlines/caps remain authoritative.
- Gate: PASS for Stage 05 dashboard acceptance. Exact next stage:
  `prompts/06_INTEGRATION.md`, only on explicit invocation. Actual publication
  identifiers are reported after verifying the feature commit and PR to main.

### Phase 04 — 2026-11-13: bounded typed backend API

- Verified GitHub PR #4 is merged; main points to
  `e5e8df2710d737d64fb0976576ef238528150c61`, tree
  `2d7808bdbd00f44fa27db3c1b56a1b658ab297ce`, exactly matching the clean local
  Stage 03 tree. Imported the SHA-verified merge object, updated origin/main and
  local main safely, verified db322e6 is an ancestor, then created `stage04-api`.
  Existing branches/work/history retained. The feature PR targets main.
- Read required guidance, specifications, status/implementation plan and complete
  Stage 04 prompt before implementation. Contract decision: default mandatory
  local_first + water_aware comparison retains baseline/water_aware/comparison
  response keys. Validated algorithms may add multi_objective; single-policy-only
  requests conflict with that contract and are 422. MODEL_SPEC null/strict-parity
  requirements override conceptual API null placeholders; no fabricated counts.
- Added errors.py, limits.py, service.py; expanded api.py/main.py/schemas.py.
  Added test_api_compare.py and test_limits.py; adjusted only foundation API
  health/unknown-route expectations to reflect newly implemented routes. All
  Stage 02/03 scientific tests remain byte-for-byte unchanged.
- Library change is only optional `checkpoint` in run_policy, called between
  jobs and surrounding final accounting. Without it, existing behavior is
  unchanged (checked against unguarded output). No scientific formula, ranking,
  input generation, model constant or fixture changed.

#### Actual API and resource behavior

- GET /api/health: cheap v1/api/available response, no simulation. GET
  /api/metadata: actual caps/defaults/presets/algorithms/weights/units/versions,
  synthetic model boundary. POST /api/compare: strict typed request and validated
  response projection over existing generation, run_policy and compare_runs.
- Same immutable snapshot generated once for the selected policies; isolated
  capacity state. Typed output includes direct/indirect/total water, IT/facility
  energy, carbon/cost, latency, accepted/rejected/completed/deadline counts/rates,
  per-site allocations, complete jobs once, full compact outcomes per policy.
- Detailed decision previews are first-N in deterministic arrival order, default
  10, max 50, disclosed by counts/truncation flags. No outcome truncation.
  Export guidance defines a join on job_id for future CSV/JSON clients; no
  stored experiment or export endpoint. Raw validated parameters permit exact
  replay, including raw objective weights rather than re-normalized guesses.
- Strict completed-ID parity gates overall difference/percent. Exact shared-job
  totals remain conditional and labeled with warnings. Nulls for undefined and
  suppressed values; negative/zero changes preserved. Timing is measured but
  excluded from scientific comparisons/experiment identity.
- 16 KiB ingress checked on Content-Length and actual streamed bytes before
  excess buffering; UTF-8 finite JSON/unique keys required. Unsupported media/
  encoding rejected. Body deadline 5 s. Count max 2,000. Egress max 4 MiB;
  oversized complete results return 503 with guidance, never silent dropping.
- One active comparison per process, no waiting queue; busy 429 + Retry-After:1.
  Worker is off the async health path and retains its permit through caller
  cancellation until actually finished. 10 s cooperative budget checks between
  jobs and report phases. Timeouts discard partial work; all exception paths
  release permits. No hard CPU preemption claim or real Render measurement.
- Safe JSON 400/408/413/415/422/429/500/503; JSON 404/405 cannot become SPA HTML.
  Validation errors return at most eight clipped field/message details without
  raw values. Internal errors are sanitized for clients and logged server-side.

#### Executed verification and evidence

- Final `make test` / `.venv/bin/python -m pytest backend/tests -q`:
  **247 passed, 1 warning in 5.82s** (185 prior cases +62 new). Existing
  Starlette/httpx deprecation warning remains, not suppressed. Test duration is
  not a simulation or production benchmark.
- Before final raw-parameter test, targeted
  `.venv/bin/python -m pytest backend/tests/test_api_compare.py backend/tests/test_limits.py -q`:
  **61 passed, 1 warning in 3.33s**; final full run includes the additional
  exact weighted-parameter replay test.
- `uvx ruff check --isolated --select E4,E7,E9,F backend scripts/export_openapi.py`:
  All checks passed. Changed Python files formatted with isolated Ruff.
- `make api-contract`: actual FastAPI/Pydantic OpenAPI exported to
  docs/openapi.json; pinned openapi-typescript 7.13.0 generated
  frontend/src/api/schema.d.ts. `.venv/bin/python scripts/export_openapi.py --check`:
  PASS, current snapshot. Runtime response schema and saved actual response
  example validate; no TypeScript/API shape invented separately.
- `make typecheck && make build`: exit 0; no TypeScript errors, 17 modules,
  JS 222.11 kB (69.66 kB gzip), CSS 1.56 kB (0.77 kB gzip). Type checks are
  TypeScript; no Python static checker is configured or claimed. Frontend changes
  are generated declarations and minimal existing-health compatibility/message,
  not dashboard functionality. Developer type regeneration uses npm; running
  the API has no required external service/API or new runtime dependency.
- Endpoint tests: defaults/all presets, exact deterministic replay excluding
  timing, optional policy/weight order, parameter replay, strict bounds and wrong
  types, NaN/Inf/duplicate keys, unknown algorithms, invalid/zero weights, extras,
  malformed JSON, complete outcome/site reconciliation and typed error envelopes.
- Real scientific integration fixtures (padded with explicit infeasible jobs to
  satisfy the public 50-job minimum) run the unmocked engine/policies/accounting
  through HTTP. Verify hand-derived 2 IT kWh -> 3 facility kWh, .8/.6/1.4 L,
  .9 kg CO2e, $.3; compare to lower-level reports. Verify zero/negative change,
  unequal completed sets with suppressed headlines, all rejected work, exact
  matched totals, and input/config hashes.
- Limits tests: max 2,000 jobs/all three policies/50 traces with full outcomes
  under 4 MiB; declared and streamed oversized input; receive/compute deadlines;
  response overflow, internal failure and recovery; busy 429; responsive health/
  metadata; raw request-task cancellation holds permit until worker completion;
  optional checkpoint stops work without mutating inputs or changing valid runs.
- Actual local response example generated via TestClient and saved in
  docs/examples/compare-request.json and compare-response.json (seed42/count50/
  typical/one trace). No fabricated response measurements or numerical promises.
- Final-source Docker build with the managed proxy CA secret:
  `docker build --secret id=proxy_ca,src=/etc/ssl/certs/ca-certificates.crt -t aquacompute:stage04-api .`:
  exit 0, image `sha256:fb8bd1bf44569662ae5c76c54bf3c1ccff8c3fdb1442e1703188309391221c0a`.
  Ran that image as a single service on custom PORT=10004. Actual HTTP responses
  validated against CompareResponse: repeated 50-job results equal excluding
  timing; 2,000 jobs/all three policies/50 traces returned all 2,000 outcomes
  per policy in 3,578,274 bytes, below the 4 MiB cap. These are local payload
  checks, not production performance or Render memory measurements.
- `python3 scripts/smoke_foundation.py --base-url http://127.0.0.1:10004`:
  PASS health, compiled HTML/assets and API/asset 404s. Chromium/Playwright
  `/workspace/work/stage04-browser.cjs`: PASS existing shell health readiness,
  metadata and real compare over HTTP; no page errors; no dashboard implemented.
  Container restart was also checked: an immediate request preceded startup
  and disconnected; after readiness, the full HTTP foundation smoke passed.
- `git diff --check`: exit 0. Scope audit retained every original path and
  unchanged scientific tests/formulas, fixture/generator/accounting/compare,
  prompts and dependency locks. Acceptance mappings include new API-05/06/07.

#### Findings and limitations

- Initial full integration run: 245 passed/1 failed. Known API wrong-method
  request returned 404 due to FastAPI's grouped _IncludedRouter not exposing
  paths on app.routes. Include the actual API router in lookup; retained the
  405 assertion and reran. Another run caught a lowered-cap assertion placed in
  a default-cap fixture; moved it to the intended lowered-cap fixture. Final
  full suite passes without weakening any Stage 02/03 test.
- Final Docker rebuild initially failed with no space left on device. Inspected
  Docker/df and removed only unused build cache (`docker builder prune --force`),
  preserving source, running container and images. Freed root filesystem from
  100% used to 59% (3.1 GiB available). Retry succeeded and the final-source
  image passed packaged HTTP/browser checks above.
- Cooperative deadlines can pass within a single generation/projection/serialize
  step before the next checkpoint; no forced thread killing. Whole results are
  validated and byte-capped after serialization; peak memory/load on Render is
  NOT_VERIFIED. One-process admission is not a multi-replica global rate limiter.
- Synthetic constant intensities, coarse latency, greedy/non-optimal policy
  behavior and matched-subset bias remain explicit. Generated contract/examples
  require regeneration when API schemas change. No full dashboard, export UI,
  accessibility audit or Render schema/plan/deployment verification claimed.
- Gate: PASS for Stage 04 API criteria; no unresolved high API/scientific defect
  in executed tests. Exact next stage: `prompts/05_FRONTEND.md`, only on explicit
  invocation. Feature commit/PR are published and verified after this log update.

### Phase 03 — 2026-11-12: three deterministic greedy policies and comparison

- Feature branch `schedulers` starts at merged main
  `c888bcce5a404b757f63f5bfb9070287e2ef751c`. GitHub main now contains Stage 02;
  its tree exactly matched the local prior-stage tree before branching. Imported
  exact merge commit objects and preserved prior local/remote branches/history.
  The requested feature PR targets **main**, not a prerequisite branch.
- User explicitly extends the original two-policy Stage 03 with normalized
  multi-objective scheduling. This direct task authorization overrides the
  original deferral. Documented that limited backend change in GOALS, PLANS,
  PRODUCT_SPEC, ROADMAP, implementation plan, MODEL_SPEC section 10 and ADRs.
- Added `simulation/policies.py`, `simulation/compare.py`,
  `tests/test_schedulers.py` and `tests/test_comparison.py`. Updated model and
  architecture docs, README, ADR-016–18 and this status. Stage 02 source,
  dependency locks, all API/frontend code and prompt files remain unchanged.

#### Implemented behavior

- All runs share one frozen Scenario; run_comparison generates once. Each run
  creates its own CapacityEngine. local_first minimizes feasible latency;
  water_aware minimizes existing accounting's total modeled liters;
  multi_objective minimizes a weighted normalized current-job score. Same
  constraints/accounting, deterministic score/latency/site-ID ties, no lookahead.
- Multi-objective axes: water L, carbon kg CO2e, modeled USD, latency ms.
  Min/max scaling uses current feasible candidates only; constant range=0.
  Finite nonnegative weights, at least one positive, normalize to one after
  max-rescaling for numeric safety; equal weights are the explicit default.
  Score is dimensionless and subjective, not liters, water-stress or a Pareto/
  global optimum. No claim that water-aware or the weighted heuristic wins.
- Complete traces retain feasibility, capacity, hypothetical candidate resources,
  normalized components/scores and chosen-rule text. Unchosen predictions never
  contribute to booked totals. No feasible site => rejection, no queue/resources.
- Reports include all policy resources/latency, completed and deadline-compliant/
  missed counts. Completion-conditional deadline compliance is distinct from
  all-generated-work deadline service rate; rejected jobs cannot masquerade as
  fully served work behind 100% conditional compliance.
- Pair comparisons to local_first require exact completed-ID set equality before
  returning aggregate water difference/headline percent. Equal counts alone do
  not suffice. Shared-ID totals/changes are explicitly conditional subset data,
  with selection-bias caveats. Negative/zero results retained. Undefined or
  overflowing percentages are None with warnings, never clamped to favorable zero.
- Frozen reports retain the exact Scenario, policy version, normalized weights
  and experiment hash. Weight changes preserve input identity but change config
  identity. Canonical JSON includes totals/rates and synthetic disclaimers, no
  timing/NaN/Inf. This internal representation is not yet a web payload contract.

#### Executed checks and actual results

- Final `make test` -> `.venv/bin/python -m pytest backend/tests -q`:
  **185 passed, 1 warning in 3.75s** (141 preserved +44 new cases). Runner
  duration is not a simulation or Render benchmark.
- `uvx ruff format --isolated backend/app/simulation/policies.py backend/app/simulation/compare.py backend/tests/test_schedulers.py backend/tests/test_comparison.py`:
  final output `4 files left unchanged`.
- `uvx ruff check --isolated --select E4,E7,E9,F backend`: `All checks passed!`.
  `uvx ruff check --isolated --select E4,E7,E9,F,I backend/app/simulation/policies.py backend/app/simulation/compare.py backend/tests/test_schedulers.py backend/tests/test_comparison.py`:
  `All checks passed!`. Ad hoc Ruff 0.17.4, no runtime dependency added.
- `make typecheck && make build`: TypeScript no diagnostics; production build
  exit 0, 17 modules, unchanged JS 222.15 kB (69.67 kB gzip), CSS 1.56 kB
  (0.77 kB gzip). These are TypeScript checks; no Python static checker is
  configured or claimed. Frontend code is unchanged and no UI work was added.
- `git diff --check`: exit 0. Scope audit confirms every original path remains
  and existing engine/accounting/API/frontend/prompt files are byte-for-byte
  unchanged. No dependency lock, deployment or paid-service change.
- Reproducibility: complete reports/JSON repeated; PYTHONHASHSEED subprocesses;
  reversed invocation order; one generator call and same Scenario object for
  all policies; future jobs cannot alter prior choices. All three run the
  2,000-generated-job capacity preset with explicit admission/rejection outcomes.
- Independent interval scan audits per-arrival capacity/feasibility/deadlines/
  latency/eligibility, and locality/water ranks against dimensional equations.
  Tests reconcile outcome/site/run resources and completion counts, zero rejected
  quantities, overload, exact release/deadline boundaries, all rejected/empty runs.
- Hand checks: nearby 6.2 L vs farther 2.3 L verifies indirect water matters.
  Capacity counterexample: locality serves the same two jobs at 102 L; greedy
  water uses 201 L, preserving -99 L / about -97.06%. Restricting the second
  job suppresses overall percentage for unequal service; a third restricted
  job proves equal counts with different IDs is not parity. These are invented
  arithmetic fixtures, not measured savings or production benchmarks.
- Multi-objective tests independently verify raw/normalized components,
  three-candidate weighted compromise, conflicting minima, constant ranges,
  infeasible-candidate exclusion, unit/weight scaling, huge finite weights,
  invalid/all-zero weights. Carbon weighting can increase water; zero and
  overflow denominators remain null with warnings. Equal facilities show zero
  advantage. Incompatible inputs, altered totals and deadline counts rejected.

#### Failures, limitations and next action

- The independent three-candidate test initially failed (184 passed/1 failed):
  hand expectation .55 was an arithmetic error; .2*.5 + .3*(1/3) + .4 = .60.
  Corrected test/docs, retained correct scoring, reran full suite to 185 passed.
- One inherited Starlette/httpx deprecation warning remains, not suppressed.
  No high unresolved correctness defect found in executed checks. No calibrated-
  data, measured savings, statistical population-benefit or optimality claim.
- Min/max normalization depends on feasible alternatives and can change ranks
  when they change; scores cannot be compared across jobs or used as physical
  consumption. Weights are subjective; matched-subset selection bias remains.
- Stage 04 must validate weights/inputs and enforce request/concurrency/compute/
  payload limits, including bounded trace previews and safe exports. Complete
  library traces must not be exposed wholesale without that work. No route added.
- NOT_VERIFIED: API, UI, production load/resource behavior, current Render terms/
  schema, deployment and full accessibility audit. Prior Docker/browser evidence
  remains historical; no new runtime/deployment verification claimed this stage.
- Gate: PASS for Stage 03 library including the user-requested third policy.
  Next: `prompts/04_API.md`. Actual publication identifiers are reported in the
  handoff after verifying the feature commit and PR targeting main.

### Phase 02 — 2026-11-12: deterministic scientific model core

- Branch: `simulation-engine`, based on `foundation` commit
  `771e6b987ecd4dc57ab9569772f134052f82a667` (PR #2). Earlier planning and
  foundation history retained. The feature PR is stacked on `foundation` while
  the prerequisite remains unmerged; no merge or main-branch rewrite authorized.
- Added seven modules under `backend/app/simulation/`: immutable validated
  models, eight-site fixture/four presets, local seeded generator, synthetic
  geometry/latency, policy-neutral event-capacity engine and pure accounting.
  No runtime dependencies added. Added shared test fixtures and seven scientific
  test files. Updated README, MODEL_SPEC section 9, architecture notes, ADR-012
  through ADR-015 and this status; Stage 00 implementation plan is preserved.
- No scheduler chooses a facility here. Engine accepts only a caller-specified
  feasible site or an explicit no-feasible-site rejection. No policy comparison,
  optimization score selection, percentages, frontend charts or simulation routes
  were implemented. Foundation health/client/frontend files are unchanged; their
  comparison-readiness contract remains the foundation's not-implemented state.

#### Model decisions and actual implementation

- Frozen/slotted inputs, nested immutable Location/tuples and synthetic provenance;
  strict finite/range checks, unique IDs, eligibility references and sorted
  arrivals/site IDs. Local Random(seed), seed 0..2^32-1, 50..2,000 jobs.
- Exact mixed-duration/slot/power distributions, deadline stress cases and four
  preset transforms are documented in MODEL_SPEC section 9 and embedded as
  immutable assumptions in each snapshot. Same seed/count preserves jobs across
  presets while facility inputs change. These are invented assumptions, not
  real facility measurements, calibrated traces or validated power benchmarks.
- Canonical JSON and SHA-256 cover complete inputs/version/provenance/assumptions.
  Actual seed=42/count=50/typical identity observed:
  `f3e4993ea80bc7b5a2f355f8830c233ed485bb80335153389f1e323e40a601b8`.
- One engine per future policy; per-site completion heaps and slot counters;
  completion release <= arrival, eligibility, capacity, modeled latency and
  deadline checks. No queue, early start, double decision or silent filtering.
  Status distinguishes not_arrived/pending/running/completed/rejected; finish
  drains accepted jobs after all arrivals are decided.
- Full-job operational resources booked only on acceptance. WUE proxy multiplies
  IT kWh; grid-water/carbon/cost multiply PUE-adjusted facility kWh. Rejections
  have zero resources and no assignment/completion. Overflow or unrepresentable
  timelines raise ValueError; accounting is checked before slot reservation.
- Aggregation requires every declared job exactly once with unchanged inputs;
  checks accepted resources against site/job equations. All sites (even unused)
  appear in totals. Zero denominators/empty latency => None. p95 is nearest rank.
  This produces one run's totals, not claims about matched-work savings.

#### Executed checks and observed outputs

- `make test` / `.venv/bin/python -m pytest backend/tests -q`: first run
  136 passed. After additional completeness, latency-quantile and invalid-resource
  cases, full suite **141 passed, 1 warning** (last full run: 17.18s).
  This includes 129 model tests plus the 12 existing foundation tests. Pytest
  durations are runner observations, not simulation/Render benchmarks.
- Final targeted `.venv/bin/python -m pytest backend/tests/test_accounting.py -q`
  checked additional per-site reconciliation assertions after the full suite:
  **12 passed in 0.65s**. No failing scientific test was ignored.
- Coverage: independent hand arithmetic, direct vs indirect units/PUE semantics,
  zero WUE with nonzero grid water, lower-WUE/higher-total-water counterexample,
  per-job/site/run reconciliation, empty/all-rejected runs, no resource use on
  rejection, complete/mutated/duplicate outcome rejection, finite-overflow safety.
- Capacity/feasibility: independent interval-scan and sorted-event oracle;
  simultaneous arrivals/releases, multiple sites, exact end-time release,
  inclusion of milliseconds converted to minutes, capacity hold through transit,
  too-large jobs, exact/tight deadlines and latency, empty eligibility, no early
  execution, complete drain, no double assignment and no future-job effects.
- Reproducibility: repeat all four presets at 2,000 jobs; separate subprocesses
  with PYTHONHASHSEED 1/97; local/global RNG isolation; frozen nested inputs;
  two independent engines sharing an unchanged snapshot; strict bad seed/count,
  NaN/Inf/coercion/coordinate/timeline tests. A prescribed single-site 2,000-job
  fixture admits/rejects every job and verifies final statuses/totals. It is a
  test allocation fixture, not a production routing policy.
- `npm --prefix frontend run typecheck && npm --prefix frontend run build`:
  exit 0, no TS errors, 17 modules; JS 222.15 kB / gzip 69.67 kB, unchanged shell.
  No frontend source changed. No new browser/Render/Docker runtime claim made.
- Ruff 0.17.4 was used as an ad hoc development tool via uvx (not a runtime
  dependency). Formatted new modules/tests; isolated lint selection
  `E4,E7,E9,F,I` passes. Initial inherited lint preferences were replaced with
  explicit isolated selection; ValueError is intentional for model-validation
  failures, for consistent future API validation handling.
  Equivalent reproducible shell command for the executed file list:
  `uvx ruff check --isolated --select E4,E7,E9,F,I backend/app/simulation backend/tests/conftest.py backend/tests/test_{accounting,capacity,feasibility,fixtures,latency,models,reproducibility}.py`.
  Output: `All checks passed!` (Ruff 0.17.4).
- `git diff --check`: exit 0. `python -m compileall -q backend/app/simulation`
  via the project venv completed. Existing dependency lockfiles unchanged.
  Retention/scope check also confirmed every existing source, dependency,
  frontend, prompt and implementation-plan file remains unchanged; only the
  intended five documentation files were updated alongside new modules/tests.
- Executed arithmetic example produced 3.0 facility kWh, 0.8 direct L,
  0.6000000000000001 indirect L, 1.4000000000000001 total L,
  0.8999999999999999 kg CO2e, $0.30000000000000004 for the documented hand fixture.
  Floating comparisons use explicit unit tolerances; these are invented test
  inputs, not facility observations or savings measurements.

#### Open limitations, gate and next action

- No high scientific defect found in this stage's executed checks. During
  review, strengthened aggregation to reject partial/altered workloads and added
  derived-intensity overflow checks before admission; corresponding tests pass.
- Low existing warning: pinned Starlette TestClient httpx integration deprecated
  in favor of httpx2. Not suppressed or changed outside this stage's scope.
- Synthetic constant intensities, homogeneous slot/power abstraction, uniform
  arrival model, invented scenarios and coarse network latency remain explicit
  limitations. No statistical population or real-world benefit inference.
- NOT_VERIFIED / subsequent stages: actual scheduling algorithms and matched-job
  fairness (03), comparison API/resource budgets (04), visualizations/exports
  (05–06), production-load/a11y/security audits, current Render schema/plan,
  live deployment, calibrated datasets and external measurement accuracy.
  Prior Stage 01 Docker evidence is historical; no Stage 02 Docker rebuild was
  needed for the internal pure-Python model tests or claimed as new evidence.
- Gate: PASS for Stage 02 only. Next exact prompt: `prompts/03_SCHEDULERS.md`.
  Commit/PR publication follows this evidence update; actual identifiers are
  returned in the handoff, not inferred or invented here.

### Phase 01 — 2026-11-12: root normalization and web foundation

- Branch: `foundation`, based on preserved Stage 00 commit
  `83a65d8f9a497e72a54301e39c362ee29c28a2e2` on `orientation-plan`.
  Stage 00 is safely preserved in draft PR #1. This feature PR is stacked on
  `orientation-plan` until that PR is merged; no existing branches/history reset.
- Moved all starter contents to root. Original placeholder root README is
  archived verbatim in `docs/ROOT_README.original.md`. Verified all 36 original
  files still exist at mapped paths; 28 are byte-for-byte unchanged, including
  AGENTS.md, all prompts, quantitative/product specs and IMPLEMENTATION_PLAN.md.
  Remaining eight files have documented foundation/status/deployment updates.
- Added backend config, typed health schema/API, factory/static serving and safe
  JSON errors; 12 automated API/config tests; pinned runtime/dev Python files;
  React/TypeScript/Vite shell, real same-origin health client, plain CSS and npm
  lockfile; Makefile, env/ignore files and executable HTTP smoke script. Updated
  root README, Docker/Blueprint, API/architecture/Render notes and ADRs.
- No engine, scenarios, scheduling policies, metadata/compare API, results,
  charts or exports implemented. Health states `model_version=not_implemented`,
  `simulation_available=false`; UI explicitly says Not yet simulated.

#### Executed verification and observed results

- Environment: Python 3.12.14, local Node 24.22.1/npm 11.9.0; Docker builds with
  Node 22 Alpine/Python 3.12 slim. Managed Docker daemon passed its local-socket
  readiness check. Chromium browser tests used `/usr/bin/chromium`.
- `uv pip compile backend/requirements.in --python-version 3.12 --output-file backend/requirements.txt`
  and the corresponding dev command: resolved and pinned 14 runtime/22 total
  dev packages. `uv venv .venv --python 3.12` and
  `uv pip sync --python .venv/bin/python backend/requirements-dev.txt`: successful.
- `make setup`: exit 0, verified standard venv/pip install and `npm ci`; npm
  installed 26 packages. Two frontend runtime and five dev direct dependencies.
  `.venv/bin/python -m pip check`: No broken requirements found.
- Final `make test && make typecheck && make build`: exit 0. Pytest:
  **12 passed, 1 warning in 0.47s**. TypeScript: no diagnostics. Vite:
  17 modules, JS 222.15 kB (69.67 kB gzip), CSS 1.56 kB (0.77 kB gzip),
  HTML 0.54 kB (0.33 kB gzip); build observed 109 ms locally, not a Render claim.
- Tests cover real health/OpenAPI without a built frontend, JSON API misses
  (including unimplemented compare), production static/SPA/assets, missing
  files, traversal/symlink escape, sanitized 500s, validated env config and
  fail-fast production startup without built index.html.
- `make serve`: production-mode local web process; then
  `python scripts/smoke_foundation.py`: PASS for health, compiled HTML, two
  assets and API/asset JSON 404s at port 10000. `make dev-backend` and
  `make dev-frontend` also started successfully; browser confirmed real Vite proxy.
- Final `docker build --secret id=proxy_ca,src=/etc/ssl/certs/ca-certificates.crt -t aquacompute:foundation .`:
  exit 0. Image `sha256:c5a711d6415a8009ce82da8c9897bd7042ef6a624618b851d383158f36f77d9f`,
  size 136,038,596 bytes. Optional build CA is not copied into image layers.
- Started image with injected `PORT=10001`, host mapping 10001:10001, and a
  second container with default PORT and mapping 10002:10000. Both
  `python scripts/smoke_foundation.py --base-url http://127.0.0.1:10001` and
  the same command for port 10002: PASS. `docker restart aquacompute-foundation`
  followed by another port-10001 smoke: PASS; no mutable server state required.
- Container inspection: runtime UID 10001, no Node executable, source is not
  writable by app user, no `/run/secrets/proxy_ca`. One Uvicorn worker is
  configured by the executed Docker CMD; no Node runtime/server or database.
- `node /workspace/work/browser-foundation.cjs` (ad hoc Playwright verification
  script outside repository): PASS for actual container React render, real
  health, keyboard retry, loading/disabled state, HTTP 503, malformed response,
  recovery, 320px viewport without overflow, and real Vite proxy. Zero page
  errors. Inspected captured mobile screenshot; no fabricated simulation data.
- Parsed render.yaml locally: exactly one Free Docker service, health path and
  Docker COPY paths valid. This is local YAML/path validation, not current
  official Render schema or account/deployment verification.
- `git diff --check`: exit 0. Document/source retention audit: PASS as above.

#### Failures found and fixed; remaining limitations

- Initial TypeScript check rejected the CSS side-effect import: added
  `src/vite-env.d.ts`, then reran checks/build successfully.
- Initial `make serve` could not import app from root: added `--app-dir backend`;
  reran actual startup and HTTP smoke successfully. The initial uv-created
  venv lacked pip; documented `make setup` creates/seeds pip and was verified.
- First container smoke could not import app.main: workspace files/directories
  had 600/700 permissions copied as root, unreadable by runtime appuser.
  Docker now normalizes `/app/backend` with `a+rX`, keeping root ownership and
  denying app write access; rebuilt and reran container/browser/restart checks.
- Low: pinned Starlette TestClient warns that its httpx integration is
  deprecated in favor of httpx2. All 12 tests pass; no warnings are suppressed.
  Revisit dev test transport during later dependency maintenance.
- Docker daemon runs rootless without working cgroup inspection; `docker top`
  returned a missing-cgroup error. This did not prevent runtime/HTTP checks.
  Actual Render 512 MB/CPU behavior is NOT_VERIFIED; no resource-speed claims.
- Docker base image tags are maintained major-version tags; platform package
  installs are fully pinned. Recheck/pin release image digests in Stage 09.
- NOT_VERIFIED: actual Render deployment/URL, current external plan terms and
  official Blueprint schema, full accessibility audit, scientific behavior and
  resource bounds for comparison requests (no comparison endpoint exists yet).
- Gate: PASS for Stage 01 foundation. Next: `prompts/02_SIMULATION_ENGINE.md`.
  GitHub publication is performed after this evidence update; actual feature
  commit/PR identifiers are reported in the handoff, not guessed in advance.

### Stage 00 preservation follow-up — 2026-11-12

- User requested Git inspection, preservation and GitHub synchronization before
  Stage 01. Stage 01 remains NOT_STARTED; no application implementation or
  directory restructuring is included in this follow-up.
- Actual local repository root: `/workspace/work/aquacompute`; current branch
  `orientation-plan`. It initially had no configured Git remote, a modified
  nested STATUS.md and an untracked nested IMPLEMENTATION_PLAN.md.
- Root-level `harness/STATUS.md` and `harness/IMPLEMENTATION_PLAN.md` do not exist.
  Both completed documents exist under `aquacompute-codex-starter/harness/`.
  Inspection confirms completed decisions, milestone/file plans, scientific
  risks, hand arithmetic and all 28 acceptance mappings are present.
- Fresh GitHub inventory confirms the same unintended outer starter directory.
  Only `main` existed at inspection, still at source commit `43ee1ac0f5e82ab3b4c6e44b809d383414d59890`;
  it contains the original NOT_STARTED status and no IMPLEMENTATION_PLAN.md.
- The GitHub connector provides branch/tree/commit/ref/PR operations despite
  the lack of a shell Git remote. Preserve the nested paths and all other
  files; publish only the two planning documents on `orientation-plan`, based
  on the actual GitHub main history rather than the synthetic local baseline.
- Re-ran `python /workspace/work/verify_stage00.py`: 35/35 baseline blob hashes
  match, 28/28 acceptance IDs mapped, only the expected two planning files
  differ. `git diff --check` exits 0. These remain documentation checks only.
- GitHub publication and PR verification will be reported with the actual
  resulting commit and URL in the handoff; no publication is inferred from
  connector availability. Preserve the original local snapshot ref as well.

### Phase 00 — 2026-11-12

- Initial status above originally recorded every phase NOT_STARTED and no
  verification; stages 01–10 remain NOT_STARTED. That history is preserved here.
- Changed files: `harness/STATUS.md`; added `harness/IMPLEMENTATION_PLAN.md`.
- GitHub read tools: recursive tree for main commit
  `43ee1ac0f5e82ab3b4c6e44b809d383414d59890` returned `truncated=false`,
  35 file blobs; all files read using pinned commit refs, plus root README read.
  Initial root-level file requests returned 404 except README; nested tree
  resolved the path mismatch. Only `main` returned in branch search.
- `git rev-parse HEAD`: local snapshot baseline
  `699ce6b3f91fc810f2d4903f81ebd8af2c46baec`; `git status --short` initially
  empty. `rg --files --hidden -g '!.git'` listed only kit files and root README;
  `git ls-files | wc -l` returned 35.
- Final source-integrity and planning coverage check:
  `python /workspace/work/verify_stage00.py` returned exit 0:
  `PASS: 35/35 baseline Git blob hashes match pinned upstream tree`;
  `PASS: 28/28 TEST_PLAN acceptance IDs mapped (no missing/extra IDs)`;
  `PASS: only STATUS.md modified and IMPLEMENTATION_PLAN.md added; local Markdown link resolves`.
  The ad hoc verification script and source-tree JSON live outside the repository
  in work/; they are not application tests or required runtime dependencies.
- `git diff --check`: exit 0, no whitespace errors. Final `git status --short`:
  modified `aquacompute-codex-starter/harness/STATUS.md`, untracked
  `aquacompute-codex-starter/harness/IMPLEMENTATION_PLAN.md`; no other changes.
  These are document/source checks, not application test results.
- NOT_VERIFIED: backend tests, TypeScript checks, npm build, Docker build/run,
  browser functionality, current external source claims, Render schema/limits
  and deployment. Application source/dependencies do not exist; this stage
  intentionally did not implement them or run speculative builds.
- Gate: PASS for the stage 00 plan; no outstanding high design contradiction
  without a concrete resolution. Deployment/runtime gates are not passed.
- Delivery limitation: copying review artifacts to the configured `/codex/browser/`
  output directory failed with filesystem PermissionError; `/codex` does not
  exist and this executor cannot create it. Source edits and verification are
  unaffected. No exported download or GitHub update is claimed.
- Next exact action: read and execute the stage 01 prompt identified above,
  inspect this status/plan, normalize layout, then build and verify foundation.

Append each completed stage as:

### Phase NN, date/time (if known)
- Gate: PASS / FAIL / NOT_VERIFIED
- Files changed:
- Commands run and observed outcome:
- What was actually verified:
- Unverified or blocked checks:
- High/medium/low defects:
- Next exact action:
