# Render Free readiness and container tests

> Historical evidence. Measurements, commands, paths and decisions describe the tested revision. See the [verification index](README.md) for later results and current instructions.

2026-12-17 UTC · PR #10 (private archive) into main · **DEPLOYABLE_LOCALLY / RENDER_NOT_VERIFIED**

## Scope and gate

Merged PR #9 at `7e849ec9329c80a0077f5fc9d61f4b44c7a612de` contains the Stage 08 head `426f6d0` and matches its tree. Started from that clean, fast-forwarded main. No changes to the model, schedulers, weights, API, UI, production package versions or base digests. The [owner guide](../RENDER_GUIDE.md) and README cover setup, costs, smoke checks and recovery. No account validation, deployment, charge, public URL or release approval.

| TEST_PLAN check | Result and scope |
| --- | --- |
| INF-01 | PASS. Clean multi-stage BuildKit build for Linux/amd64. Docker image ID `sha256:04f59d9d3ca36325c60f4021881e1edd7e909b56055867ddc003fae5d6a394e5`, inspect Size 82,639,229 bytes. Local ID, not a published registry digest. |
| INF-02 | PASS. Read-only container served HTML, both referenced JS/CSS assets, SPA reload, metadata, OpenAPI and health. Missing assets/API routes stayed 404. |
| INF-03 | PASS. Observed Uvicorn PID 1, one worker, 0.0.0.0 on injected PORT 10001. Separate default 10000 launch via host 10002, stop, start and replay passed. |
| INF-04 | PASS. Real comparisons, reconciliation, repeatability, UI workflows, methodology equations, JSON and CSV exports against packaged app. |
| INF-05 | PASS for public [JSON Schema](https://render.com/schema/render.yaml.json), SHA-256 `cd87c5fb74d74772a590c0c540acf9d5d80f541c676d945b876bed61e92a25dc`. Account-side validation, service name availability and live network remain NOT_VERIFIED. |

## Platform and configuration review

Checked official references on the date above. The [Free plan](https://render.com/docs/free) and [compute table](https://render.com/docs/compute-plans) describe **0.1 CPU, 512 MB**, ephemeral storage, idle spin-down after 15 minutes and roughly a minute to wake. Kept Stage 07/08's 0.5 CPU, 512 MiB and no-swap regression test. Added a separate 0.1 CPU, 512,000,000 byte and no-swap Docker test. Decimal bytes and zero swap are conservative test choices. No equivalence to Render host scheduling, contention, registry access, network, wake time or quotas is assumed.

- [Blueprint](https://render.com/docs/blueprint-spec) defines exactly one Free Docker web service on main, root context and Dockerfile. The service trigger is off for manual updates. Blueprint changes can still deploy unless the owner disables Auto Sync. No start override, disk, database, credentials or remote API. APP_ENV, LOG_LEVEL and PYTHONUNBUFFERED agree with the runtime. Render supplies PORT.
- [Docker support](https://render.com/docs/docker) covers Git builds with BuildKit. Render explicitly specifies [linux/amd64 for prebuilt images](https://render.com/docs/deploying-an-image). We tested that architecture for this Git build. CI uses an empty Docker client auth config. Anonymous fetch and execution here and in Actions do not prove Render egress. Check the first build for registry rate limits or retired digests.
- [Web services](https://render.com/docs/web-services), [health checks](https://render.com/docs/health-checks) and [deploy lifecycle](https://render.com/docs/deploys) match the shell-free exec, dynamic port and cheap GET /api/health. HTTP must succeed within five seconds once running. The measured launch interval includes container creation and health polling. It is separate from single-request latency and from Render's 15-minute startup allowance. Stop used the default Render 30-second grace interval.
- The final stage copies Python dependencies, backend and compiled frontend only. UID/GID 10001, source non-writable, no Node, installed pip or test tools, no local writes needed. Same-origin /api routes require no permissive CORS. Local BuildKit CA was a transient secret mount and absent at runtime. No credentials required. Avoid sending secrets as service build arguments.
- Standard Uvicorn access logs could include arbitrary URL parameters. Disabled those logs while retaining process/error logs. Canary in health query and invalid POST absent from captured logs. Shutdown logged completion with no traceback on that path. Error handling returns bounded field details or safe 500. Server-side exceptions can include tracebacks. Protect logs, avoid sensitive inputs and check [platform logs](https://render.com/docs/logging) after deployment. The canary does not establish universal redaction.
- [Request bounds](../API_SPEC.md#resource-limits-and-safe-execution) remain 16 KiB in, 4 MiB out, 2,000 jobs, 50 decisions per policy, five seconds for the body and a cooperative ten-second compute budget. One active comparison per worker, no queue. Live 413, 422 and busy 429 checks plus timeout, disconnect, cancellation and recovery coverage. Cooperative checks are neither hard process deadlines nor public traffic rate limiting. The probe is a small finite sample.

## Supply chain and publication

**RT-05 LOW, mitigated with residual limits.** All 14 runtime and 23 development pins have SHA-256 artifact lists. Require wheel-only, hash-checked installs with pip and in both uv Docker installs. Existing versions retained. The runtime scan parser now joins hash continuations and rejects unknown/duplicate entries. Four test cases protect inventory coverage. A deliberately wrong SHA-256 for annotated-doc 0.0.6 failed uv installation with a hash mismatch. Future refresh instructions are in the guide. Review new artifacts before accepting hashes. Index-provided hashes protect subsequent downloads against changes, without proving author identity.

Verified the [Chainguard public signer](https://www.chainguard.dev/docs/chainguard/containers/security-and-compliance/verifying-chainguard-images-and-metadata-signatures-with-cosign) for the Wolfi/glibc Python 3.15 digest. CI downloads Cosign 3.1.7 with a pinned SHA-256, checks the exact certificate identity, issuer, manifest claims and transparency-log evidence before building. Kept pinned build tools, npm lock integrity and all Trivy gates. No independent signatures established for Node, uv, npm, wheels or the resulting application image. Render's own Git build does not automatically run GitHub's signature check. Require green CI on the exact approved source.

**RT-01 MEDIUM open.** Extreme weight ratios can round to zero. No change to documented binary64 behavior, scientific parity or replay. Avoid exact-preference claims. **RT-06 LOW open.** GitHub still reports private and no tracked project LICENSE exists. Owner must resolve publication and licensing before public-source/reuse claims. No permission or visibility change. Previous dispositions in [Stage 08](RED_TEAM_REPORT.md) and [Stage 07 remediation](SECURITY_REMEDIATION.md) remain historical.

## Local verification

Working directory was the repository root. The local Docker daemon inherited parent limits and had no cgroup driver. Local results are functional only. See local evidence (private archive). Startup on injected port took 4.831 s. Default port took 3.844 s, SIGTERM drain 1.077 s, restart 1.458 s. Health during active work took 24 ms. Exact image ID and scan are retained. Trivy 0.77.0 DB 2026-12-17T19:10:02Z reported zero findings at every severity, including HIGH and CRITICAL, across 35 OS packages and all 14 locked runtime Python packages. This is a point-in-time check of known advisories.

```bash
make setup-backend
.venv/bin/python -m pip check
make lint-backend
make test
.venv/bin/python scripts/export_openapi.py --check
make api-contract
git diff --exit-code --stat -- docs/openapi.json frontend/src/api/schema.d.ts
/workspace/tools/actionlint -shellcheck='' .github/workflows/ci.yml
python -c "import json,yaml,jsonschema;jsonschema.validate(yaml.safe_load(open('render.yaml')),json.load(open('/workspace/stage09/official/schema.json')))"
/workspace/stage09/cosign verify --certificate-oidc-issuer=https://token.actions.githubusercontent.com --certificate-identity=https://github.com/chainguard-images/images/.github/workflows/release.yaml@refs/heads/main cgr.dev/chainguard/python@sha256:e236d0b4397bb55a0daa127df8734bba2a13c38305a71d1ffce4a3d0ba31b5fe
docker build --platform linux/amd64 --pull --no-cache --secret id=proxy_ca,src=/etc/ssl/certs/ca-certificates.crt -t aquacompute:stage09 .
/workspace/tools/trivy image --cache-dir /workspace/stage09/trivy --scanners vuln --list-all-pkgs --format json --output /workspace/stage09/scan.json aquacompute:stage09
.venv/bin/python scripts/verify_image_scan.py /workspace/stage09/scan.json --image-id sha256:04f59d9d3ca36325c60f4021881e1edd7e909b56055867ddc003fae5d6a394e5
.venv/bin/python scripts/smoke_container.py --image aquacompute:stage09 --name aquacompute-stage09-browser --port 10001 --keep-running --output /workspace/stage09/local-container.json
export PLAYWRIGHT_CHROMIUM_EXECUTABLE=/usr/bin/chromium AQUACOMPUTE_TEST_URL=http://127.0.0.1:10001
make lint-frontend test-frontend typecheck build test-browser test-integration
docker rm -f aquacompute-stage09-browser
.venv/bin/python scripts/probe_deployment.py --image aquacompute:stage09 --output /workspace/stage09/local-deployment.json
```

All passed within stated scope. Backend 344 passed in 18.99 s, one Starlette TestClient/httpx deprecation warning. Frontend 61 passed in 9.05 s. Vite emitted HTML 0.58 kB, CSS 25.81 kB, JS 429.54 kB. Chromium 6 passed in 34 s and 18 in 1.5 min including desktop, tablet, narrow mobile, accessible controls, failure and retry. Normal journeys used Docker. Adversarial scenarios and injected internal failures use the existing separate test-only server. No Firefox/WebKit or physical device claim. Generated contracts unchanged.

## Hosted verification of implementation commit

Run 50157656695 (private archive) for PR head `9f93b2965662b0e168cb2abe77f99a5d63818760` passed both jobs on GitHub's generated merge checkout `0effa1ce160b894d7446251fcf09854f4f522a83`. The following measurements belong to this run. See the PR checks for the subsequent documentation/evidence commit. Hosted evidence (private archive) from artifact 17162999880 was checked against GitHub's ZIP SHA-256 `d69753dbb1d040af42d35c95231d3de62b939048f85a21eeb086e33beb1fa184`. Both raw scan JSON files use lossless gzip. Run `sha256sum -c SHA256SUMS` from the archive directory (private archive) to verify retained files.

- `verify` passed 344 backend, 61 frontend, 6 + 18 Chromium, lint, type, contract and build checks. `container` passed publisher verification, anonymous image pulls, `docker build --target backend-tests .` (344 passed, one warning), production build, scan and all probes in [the workflow](../../.github/workflows/ci.yml).
- Hosted image `sha256:d6c54b0ccf53859ef629cec4765e377357059ace89c44c287c17c020bfafa6e9` was 82,639,229 bytes. Trivy 0.77.0, DB 2026-12-17T19:10:02Z, 35 Wolfi + 14 Python packages, zero findings across all severities. Distinct Docker build IDs are recorded independently.
- At 0.5 CPU, 512 MiB, no swap, 48 samples across 12 cases matched the Stage 06 scientific fingerprints. 408 at 5,001 ms for slow input, admission held after disconnect then recovered to 200. Twenty maximum repeats and eight slow readers passed, including health/recovery. Cgroup peak through that sustained test was 111,702,016 bytes after the most recent restart.

### Additional 0.1 CPU deployment exercise

`.venv/bin/python scripts/probe_deployment.py --image aquacompute:ci --require-limits --output "$RUNNER_TEMP/qa-evidence/deployment.json"`

Both Docker and the kernel enforced CPU quota 10000/100000, memory.max 512000000 and memory.swap.max 0. The container was read-only. HTTP client times include body read and exclude local audit. Seed 42, three policies and 50 decisions per policy throughout. Checked every response against prior scientific fingerprints excluding only timing. This uses the default job count with expanded policy and trace settings.

| Observation | Hosted Docker result |
| --- | --- |
| Cold run to healthy / restart to healthy | 5.632 s / 5.523 s, image already built |
| Typical 300 first / warm repeats | 1.198 s / 0.766 and 0.861 s |
| Typical 2,000 three runs | 4.574, 4.551 and 4.588 s |
| Heatwave / scarcity / capacity 2,000 | 4.679 / 4.668 / 4.479 s |
| Largest observed response | 3,593,021 bytes, scarcity |
| Peak cgroup charge through matrix / after restart replay | 101,875,712 / 92,332,032 bytes. Includes observer, separate cgroup lifetimes. No observed max, OOM or OOM kill events. |
| Concurrent comparison / health | 429 comparison_busy / 200 in 111 ms |
| SIGTERM during maximum comparison | Active response completed in 4.597 s, stop returned in 4.705 s, shutdown logged, exit 0, log marker absent |
| Recovery | Maximum capacity workload HTTP 200 in 4.910 s after restart, fingerprint identical |

The largest requests hold the single permit for several seconds. Simultaneous users will need to retry. These runs give no sustained capacity guarantee for Free, and slower hosts could hit the 503 compute guard. The cgroup observations cover the reported phases, not an unsampled lifetime after the last snapshot.

**Conclusion. Stage 09 PASS for the documented local gate.** No unresolved severity-1/2 finding in scope. Render deployment and public release remain unverified and unauthorized.
