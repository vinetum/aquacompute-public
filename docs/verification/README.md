# Verification and release evidence

Use the [31 acceptance criteria](../TEST_PLAN.md) to assess a release. A passing run covers the revision and environment named in its record. Hosted CI exercises local containers on GitHub runners. A live deployment requires a separate [service check](../RENDER_GUIDE.md#verify-the-live-service).

## Run the checks

From the repository root with Python 3.12+, Node 22.12+, npm and Make, run the following.

```bash
make setup
.venv/bin/python -m pip check
make lint-backend test
make lint-frontend test-frontend typecheck build
.venv/bin/python scripts/export_openapi.py --check
make api-contract
git diff --exit-code -- docs/openapi.json frontend/src/api/schema.d.ts
(cd frontend && npx playwright install --with-deps chromium)
make test-browser test-integration
```

Contract regeneration uses the npm registry and writes the snapshot and declarations. Use a clean checkout. Browser tests serve the compiled app on local ports 10005 and 10006. A separate test-only server on 10009 supplies synthetic edge cases. For installed Chromium, set `PLAYWRIGHT_CHROMIUM_EXECUTABLE` to its path. Unset it when using Playwright browsers.

The [CI workflow](../../.github/workflows/ci.yml) runs the full Chromium suites, plus the dashboard and reproducible journeys on Firefox and WebKit. To reproduce the latter from the repository root after building, run the following.

```bash
cd frontend
npx playwright install --with-deps firefox webkit
for browser in firefox webkit; do
  npm run test:browser -- --browser="$browser"
  npm run test:integration -- --browser="$browser" --grep 'complete reproducible user journey'
done
```

### Container and scientific checks

```bash
docker build --target backend-tests .
docker build --no-cache --pull -t aquacompute:local .
mkdir -p qa-evidence
.venv/bin/python scripts/smoke_container.py --image aquacompute:local --name aquacompute-check \
  --port 10001 --output qa-evidence/container.json
```

For the complete security and constrained resource checks, use the workflow's container job. It verifies the Python base signature, runs tests on the runtime interpreter, checks the image with Trivy, reads kernel limits, and exercises busy responses, disconnects, replay and restarts. Run disruptive probes only on disposable local containers. Missing scan coverage or any HIGH or CRITICAL finding fails the gate.

The [replay baseline](INTEGRATION_METRICS.json) supplies scientific fingerprints to [benchmark.py](../../scripts/benchmark.py) and [probe_deployment.py](../../scripts/probe_deployment.py). Retain the original bytes when moving the file. Compare identical parameters and model versions, excluding only response timing. [Browser observations](INTEGRATION_BROWSER_OBSERVATION.json) describe one environment and are not a speed guarantee.

## Regression baseline

For the public documentation cleanup, compare against merged revision `77afd99`. Use the FastAPI test client to submit all four scenarios with (job count, seed, decision limit) set to (50, 0, 0), (300, 42, 10) and (2000, 4294967295, 50). Run each once for the default pair and once with multi-objective weights of 1, 2, 3 and 4 for water, carbon, cost and latency respectively. All 24 parsed responses matched the baseline after removing only top-level `timing` and hashing canonical JSON. This check covers generated inputs, assignments, resource totals, parity, warnings and previews. It does not measure production speed.

## Evidence by topic

| Record | What it establishes |
| --- | --- |
| [Release audit](RELEASE_REPORT.md) | All 31 criteria at the verified release, including cold wake, exports and a 2,000-job live run |
| [Integration](INTEGRATION_REPORT.md) | API and browser reconciliation, exports, deterministic replay and resource observations |
| [Quality audit](QA_REPORT.md) and [image remediation](SECURITY_REMEDIATION.md) | Original failed image gate, affected packages, fixes and subsequent verification |
| [Adversarial review](RED_TEAM_REPORT.md) | Hand-derived counterexamples, floating-point limitations, supply-chain risks and review scope |
| [Deployment readiness](RENDER_READINESS.md) | Configuration, enforced resource profiles, restart and recovery before public deployment |

These are dated observations. Earlier reports retain original run identifiers, historical paths and commands for provenance. Some outputs refer to private archives. Use the commands above for a current checkout. See [source history and licensing](../PUBLICATION.md) for the public export boundary.

## Dispatch Blue

[PR #3](https://github.com/vinetum/aquacompute-public/pull/3) merged the interface shown in the [README](../../README.md). [All four checks on d0deea7](https://github.com/vinetum/aquacompute-public/actions/runs/51256732200) passed, including 344 backend tests, 61 frontend tests, Chromium (7 + 18), Firefox (7 + 3) and WebKit (7 + 3). The hosted container scan counted 12 MEDIUM entries and no HIGH or CRITICAL entries. A local build had exhausted disk space. Public deployment evidence below covers the earlier revision.

- `make lint-backend test api-contract` passed Ruff and 344 tests with one Starlette/httpx deprecation warning. `.venv/bin/python scripts/export_openapi.py --check`, `git diff --exit-code -- docs/openapi.json frontend/src/api/schema.d.ts` and `.venv/bin/python -m pip check` passed.
- `make lint-frontend test-frontend typecheck build` passed lint, 61 tests, TypeScript and the production build. `PLAYWRIGHT_CHROMIUM_EXECUTABLE=/usr/bin/chromium make test-browser test-integration` covered 7 dashboard and 18 integration checks, including axe, navigation, inspection, exports, failure recovery, parity and replay. Browser automation does not establish complete WCAG conformance or physical-device usability.
- Served each build with `APP_ENV=production STATIC_DIR="$PWD/frontend/dist" .venv/bin/python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 10025 --workers 1 --no-access-log`. `.venv/bin/python scripts/smoke_foundation.py --base-url http://127.0.0.1:10025` passed. Retrieved all three local webfonts and both license notices and compared bytes against source.
- Additional Playwright review captured initial, two-policy, three-policy, facilities, decisions and methodology views at 320, 390, 834, 1366 and 1440 CSS pixels. At each width, compared parsed POST bodies and responses with the pre-edit build on main. All ten matched after excluding only response `timing`. Used Typical, 300 jobs, seed 42, 10 previews, default pair and then all policies with four unit weights. Adjusted hatching, the short-screen rail and navigation after inspecting the rendered views. A 2,000-job run with a ten-digit seed exposed horizontal scrolling inside the seed field on tablets. Reduced its padding and type size at intermediate widths and added a maximum-seed fit check. WebKit also reported overflow at 1366 and 1440 px on `845fd02`, so the wide rail now leaves extra room for the caret. The same assertion runs on all three engines.

## Live release checks

**REL-01 PASS, December 22, 2026 UTC.** The public URL served the compiled application and ran comparisons. The owner identified [6f34377](https://github.com/vinetum/aquacompute-public/commit/6f34377420a0249f50d820dae8183d6792f9c9fe) as the Docker deployment on Render Free.

- Rechecked the [workflow on the deployed source](https://github.com/vinetum/aquacompute-public/actions/runs/50903665992). All four jobs passed. Logs show 344 backend tests on each interpreter, 61 frontend tests, Chromium 6 + 18, Firefox 6 + 3 and WebKit 6 + 3. The production build, image security gate, resource limits and restart checks passed in CI. These checks resolve the earlier local build limitation.
- Ran `npm --prefix frontend ci --offline`, `make setup-backend` and `make build`. The first browser test invocation stopped before running tests because the auxiliary test server needed the compiled UI. Building the UI resolved it. All selected journeys targeted the external origin.
- Ran the commands below with a fresh headless Chromium session. Smoke checks passed for health, HTML, both assets, license notices and both JSON 404 paths. Five Playwright tests passed with zero retries or skips. Desktop, tablet and mobile flows included JSON/CSV checks, inspection, methodology, replay and an offline retry. Browser checks also verified direct SPA reload and signed-out access to the repository, model, sources and license.
- Used the [guide's request](../RENDER_GUIDE.md#verify-the-live-service) twice and repeated it at 2,000 jobs with 50 decision previews per policy. Compared parsed responses excluding only `timing` and ran `audit(data)` from [verify_integration.py](../../scripts/verify_integration.py) on each. Both workloads matched local `execute_comparison` output. Live metadata and OpenAPI matched the checked source. Requesting 2,001 jobs returned 422. [Observed timings and accounting](RELEASE_REPORT.md#live-render-verification) are individual observations.
- **Cold start.** After a 16-minute audit pause, a fresh Chromium session saw the Render wake page (503), three aborted requests during refresh and automatic recovery. The dashboard was ready in 19.11 s. A fresh health check and 300-job comparison returned 200. The scientific response matched the pre-idle result exactly after removing timing.
- **Owner checks.** Review Render Events, Logs, usage, billing and automatic update settings privately. The pre-launch caveat in the deployed Methodology panel is outdated for this tested URL. RT-01 and RT-05 remain documented limitations. No high-severity issue was observed.

```bash
BASE=https://aquacompute-demo.onrender.com
.venv/bin/python scripts/smoke_foundation.py --base-url "$BASE"
PLAYWRIGHT_CHROMIUM_EXECUTABLE=/usr/bin/chromium AQUACOMPUTE_TEST_URL="$BASE" \
  npm --prefix frontend run test:integration -- \
  --grep 'complete reproducible user journey|maximum workload retains|backend network unavailability' \
  --reporter=list,json --timeout=120000
```


## Source export verification · 2026-12-21 UTC

- **History.** The owner verified the encrypted backup. The private main ref and 24 other refs matched the snapshot. See the [publication and licensing review](../PUBLICATION.md). All 35 original commit IDs changed. Checked all messages, dates, ordered parents and retained Git tree entries against the original. The 90 private archive objects and original commit IDs are absent from the filtered object database. Filtering preserved the replay fixture, dependency locks, simulation, schedulers, API and tests.
- **Links.** Two dashboard source links and both methodology links now use the independent repository. Updated onboarding and labeled private references. Earlier revisions, IDs, reviews and CI results in historical reports describe the original development repository. Check [Actions](https://github.com/vinetum/aquacompute-public/actions) for the exact source revision under review.
- **Local checks.** `make setup`, `.venv/bin/python -m pip check`, `make lint-backend test` (344 passed, one Starlette warning), `make lint-frontend test-frontend typecheck build` (61 passed), `.venv/bin/python scripts/export_openapi.py --check`, `make api-contract` with no generated diff and `actionlint .github/workflows/ci.yml` passed. Checked all seven bundled license texts, the MIT and Vite notices and four compiled GitHub URLs.
- **Scientific checks.** One local Uvicorn worker served the production build. `.venv/bin/python scripts/smoke_foundation.py --base-url http://127.0.0.1:10025` and `.venv/bin/python scripts/verify_integration.py --base-url http://127.0.0.1:10025 --samples 2 --output ../matrix.json` passed. All four presets, three policies and 50, 300 and 2,000 jobs passed replay, accounting, feasibility and comparison checks.
- **Security.** `npm --prefix frontend audit --json` and `uvx pip-audit --strict --disable-pip --no-deps -r backend/requirements-dev.txt -f json` found no known vulnerabilities in the locks. Gitleaks 8.30.1 reported zero findings on the filtered history's decoded objects and export files. Review the destination independently after transfer.
- **Local limits.** A Docker build on the Cloud VFS storage driver exhausted the local disk and interrupted browser checks. Released temporary build cache and reinstalled locked frontend packages. `PLAYWRIGHT_CHROMIUM_EXECUTABLE=/usr/bin/chromium make test-browser test-integration` then passed all 6 browser and 18 integration tests. The production image and cross-browser checks require confirmation on the destination's hosted workflow. No live deployment or public visibility change was authorized.

## Earlier local release commands

The historical paths and tool installations below describe the release audit environment.

From the repository root, local commands are grouped by purpose. The [workflow](../../.github/workflows/ci.yml) records exact hosted invocations with the two enforced Docker profiles. Local test-only WebKit libraries were extracted from signed Debian package indexes into a workspace directory. No machine-wide installation was required.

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
