# Run AquaCompute as one Render Free web service

**[Live demo](https://aquacompute-demo.onrender.com) · Verified December 22, 2026.** See the [live checks](../harness/RELEASE_REPORT.md#live-render-verification) for observed behavior and the [readiness report](../harness/RENDER_READINESS.md) for earlier Docker tests. The owner reports a Free Docker service at [`6f34377`](https://github.com/vinetum/aquacompute-public/commit/6f34377420a0249f50d820dae8183d6792f9c9fe). Only the owner can check the Render account, billing and service settings.

The setup instructions below were reviewed against Render documentation on December 17, 2026. Check current terms before creating or changing a service. The existing demo requires no new Blueprint. Creating a Blueprint starts deployment and can expose the app even when the GitHub repository is private.

## Before you click Deploy

1. Wait for release review and owner approval. Confirm the intended audited commit is on `main` in [vinetum/aquacompute-public](https://github.com/vinetum/aquacompute-public), its CI is green and its [Blueprint](../render.yaml) is present. Keep a record of the commit and last known good deploy. AquaCompute uses the [MIT License](../LICENSE). Keep the original history private and follow the [publication checklist](PUBLICATION.md) before sharing source links. The demo needs no accounts or personal data from visitors.
2. Open [Billing → Monthly Included Usage](https://dashboard.render.com/billing#included-usage). Check your workspace plan, remaining usage, payment method and build pipeline spend limit. Do not accept upgrades, paid compute, a Performance pipeline, extra resources or new payment terms without separate approval. Stop if the preview or pricing is unclear.
3. Read the [Free limits](https://render.com/docs/free), [compute table](https://render.com/docs/compute-plans), [pricing](https://render.com/pricing) and [build pipeline rules](https://render.com/docs/build-pipeline). Terms can change and your workspace may have different allowances.

| Published limit | What it means for the owner |
| --- | --- |
| Free web instance, 0.1 CPU and 512 MB RAM | Use one worker and one service. The 0.5 CPU instance is a different plan. Expect occasional contention. Free is for demonstrations with no uptime promise. |
| Idle after 15 minutes without inbound traffic | A visit can see a loading page for about a minute during wake-up. Let it finish and retry. Avoid artificial keep-alive traffic. |
| 750 shared Free instance hours per workspace per calendar month | Sleep consumes no instance hours. Exhaustion suspends Free services until reset. Hours do not roll over. Count other services too. |
| Hobby includes 5 GB outbound and 500 standard build minutes/month | Listed overages are $0.15/GB and $5/1,000 build minutes. With billing enabled, extra usage can incur charges. A pipeline spend limit covers builds only. With no payment method, bandwidth exhaustion suspends Free services and exhausted minutes disable new builds for the month. A reached pipeline limit also prevents new builds. |
| Ephemeral disk and no Free shell | Files disappear on restart, sleep or deploy. No database or disk is required. JSON and CSV are generated in your browser. Save them before leaving the page. Use the dashboard logs for diagnostics. |

## Connect GitHub and review the configuration

1. Sign in to the [Render dashboard](https://dashboard.render.com/) in the intended workspace. Under account settings → **Account Security → Git Deployment Credentials → Add credential**, choose GitHub. Authorize the [integration](https://render.com/docs/git-provider) only for the approved deployment repository. If already connected, confirm access to the approved repository and verify its commit after any history rewrite. There is no need to make the repository public or add a token to the app.
2. Select **New → Blueprint**. Click **Connect** next to that repository. Give the Blueprint a name, select branch **main** and keep the root **Blueprint Path** at `render.yaml`. Compare the proposed changes with the following table. Stop on errors, a name collision, adoption of an existing service or any extra resources. Resolve a name conflict through a reviewed change to the Blueprint.
3. Verify [Blueprint settings](https://render.com/docs/blueprint-spec) and a zero-cost Free instance before approval.

| Field | Expected value |
| --- | --- |
| Service | Exactly one new Web Service, `aquacompute-demo`, **Free**, Git branch `main` |
| Runtime | Docker, context `.`, Dockerfile `./Dockerfile`, no root directory override |
| Build and start | Leave custom build, pre-deploy and Docker command fields empty. Docker builds the UI and installs locked wheels. Keep the image entrypoint and CMD. |
| Health Check Path | `/api/health` |
| Environment | `APP_ENV=production`, `PYTHONUNBUFFERED=1`, `LOG_LEVEL=info`. Let Render supply `PORT`. Leave `STATIC_DIR` unset. No secrets, registry credentials, proxy CA, storage, CORS settings or separate UI host needed. |
| Updates | Service Auto-Deploy off. [Blueprint sync](https://render.com/docs/infrastructure-as-code) is a separate control and defaults to automatic. Disable Auto Sync when offered or immediately after creation under Blueprint → Settings → Auto Sync → No. |

4. **Only with explicit authorization for public deployment**, choose **Deploy Blueprint**. Open the new service → **Events** → the deploy. Compare the commit SHA with the approved commit. Inspect build output for the Node build, locked Python installation and final runtime image. Under **Logs** look for Uvicorn startup, binding to all interfaces and application startup complete. Wait for a successful health check and Live state. Record the real service URL from the dashboard.
5. For future approved changes review the diff first. Use **Manual sync** for Blueprint changes, which can redeploy affected services. For code alone use service → **Manual Deploy → Deploy latest commit** only after confirming the latest commit is the approved one.

## Verify the live service

Repeat these checks after any approved deployment. For the current demo use `https://aquacompute-demo.onrender.com`. Keep operational logs and account details private.

Copy the actual HTTPS origin into the prompt below without a trailing slash. Let the service wake in a browser first. These commands require curl and exercise real synthetic work.

```bash
read -r -p "Render service origin: " BASE
curl -fsS "$BASE/api/health"
curl -fsS "$BASE/api/metadata"
curl -fsS -H 'Content-Type: application/json' \
  -d '{"seed":42,"job_count":300,"scenario":"typical","algorithms":["local_first","water_aware","multi_objective"]}' \
  "$BASE/api/compare"
```

- [ ] Expect HTTP 200 JSON, healthy API with `simulation_available=true`, metadata for supported presets and computed policy metrics. Record the commit, URL and UTC time privately.
- [ ] Open `/` on desktop and mobile, reload `/experiment/replay`, check CSS/JS loads in browser Network and confirm unknown API and missing asset URLs return 404.
- [ ] Run Typical, 300 jobs, seed 42 and all policies twice. Compare job IDs, accounting and decisions across runs, excluding elapsed timing. Inspect feasibility, methodology and synthetic-data labels. Check that different completed-job sets suppress overall savings. Verify downloaded JSON and CSV against displayed units and metrics.
- [ ] Review **Logs**, **Events** and usage. After 15+ minutes with no traffic, time the next visit and repeat health and one comparison after wake. Record failures as well as successes. Do not publish the URL or claim live verification before the authorized checks pass.

## Diagnose or roll back

- **Build failure.** Check the failed step, branch, context, lockfiles and access to Docker Hub, GHCR, cgr.dev, npm and PyPI. [Docker builds](https://render.com/docs/docker) use BuildKit. Service variables can be build args, so never place credentials there. Stop on a digest, signature or hash mismatch. Investigate the artifact and rerun CI instead of removing integrity checks.
- **Port or health failure.** In [web service settings](https://render.com/docs/web-services) keep `0.0.0.0:$PORT` (default 10000) and avoid reserved ports 18012, 18013 and 19099. Check for an overridden command, missing assets or import failures. [Health checks](https://render.com/docs/health-checks) require 2xx/3xx within five seconds. A new instance has 15 minutes to become healthy. Persistent failures remove a running instance from traffic after 15 seconds and trigger restart after 60 seconds. [Deploy limits](https://render.com/docs/deploys) include 120 minutes to build, 15 minutes to start and a default 30 seconds between SIGTERM and forced termination.
- **Blank page or 502.** Wait for wake-up, check the deploy event and logs, then verify health, compiled assets and same-origin API. For memory kills check pressure and use fewer jobs. Avoid adding workers.
- **Request rejected.** See the [API limits](API_SPEC.md#resource-limits-and-safe-execution). Retry a busy 429 after the suggested delay. Reduce payload for 413, correct fields for 422 and reduce jobs/trace length for 503. Repeated 5xx errors merit investigation. Uvicorn access logging is disabled. Keep server error logs private and redact before sharing.
- **Bad deploy.** Select service → **Events** → a known good previous deploy → **Rollback → Rollback to this deploy**. [Free rollbacks](https://render.com/docs/rollbacks) are restricted to the two most recent previous deploys. Confirm the resulting commit, environment, health and smoke tests. Check that service auto-deploy and Blueprint sync remain disabled. Reconcile configuration and fix or revert the change in Git before the next deploy. If rollback is unavailable, suspend the affected service if necessary and use a reviewed fix with a fresh CI pass.

## Maintainer checks before deployment

From the repository root with Docker BuildKit and `make setup` complete, run these checks with localhost ports 10001 and 10002 free.

```bash
docker build --pull --platform linux/amd64 -t aquacompute:local .
.venv/bin/python scripts/smoke_container.py --image aquacompute:local --port 10001 --output /tmp/aqua-smoke.json
.venv/bin/python scripts/probe_deployment.py --image aquacompute:local --require-limits --output /tmp/aqua-deployment.json
```

The last command requires cgroup v2 with Docker resource enforcement. Omitting `--require-limits` allows a functional check where cgroups are unavailable. Check the report's limits field before interpreting measurements.

For a reviewed lock refresh, regenerate both files with uv and inspect every pin and hash change. To request a specific upgrade use `--upgrade-package` deliberately. Recheck both Python interpreters, scan the rebuilt image and replay the scientific checks. Keep binary-only installation and the CI publisher check enabled.

```bash
uv pip compile --python-version 3.12 --generate-hashes --no-header --no-annotate backend/requirements.in -o backend/requirements.txt
uv pip compile --python-version 3.12 --generate-hashes --no-header --no-annotate backend/requirements-dev.in -o backend/requirements-dev.txt
```
