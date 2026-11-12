# Render deployment and cost guide (reviewed 2026-11-07)

## Why one Docker web service

AquaCompute v1 is a Python FastAPI backend and compiled static React frontend in one Docker container. This avoids separate frontend-to-backend CORS, split hosting setup, two sleeping services or mandatory paid storage. `render.yaml` describes one `type: web`, `runtime: docker`, `plan: free` web service. `Dockerfile` compiles frontend using Node in a build stage; the final running image uses Python. Render injects `PORT`, so Uvicorn must bind `0.0.0.0:${PORT}`.

Stage 01 provides the expected source directories, pinned dependencies, lockfile
and static serving for the web foundation. The complete simulation is not yet
implemented. Current Render account deployment, Blueprint validation and actual
free-tier performance must still be verified during stages 09–10; the plan facts
below retain their original review date rather than a new verification claim.

## Verified Render Free tier considerations

- Free web services have **512 MB RAM and 0.1 CPU** in the current compute-plan reference. Avoid heavy backend math libraries and excess Gunicorn workers.
- Free web services **spin down after 15 minutes without inbound traffic** and may take about one minute to start again.
- Free filesystem data is **ephemeral** across restarts, spin-downs and redeployments. Never rely on local SQLite, permanent saved experiments or mutable files for production persistence.
- Workspace free instance hours, bandwidth and pipeline build-minute limits apply. Review usage in the Render dashboard; terms can change.
- Free web services are for hobby/test demos, not uptime-sensitive production. Test cold-start UX for recruiters. They can see a loading page before the site wakes up.
- Render Free Postgres also has a time-limited free tier; avoid adding a database for v1.

Official references:
- https://render.com/docs/free
- https://render.com/docs/compute-plans
- https://render.com/docs/blueprint-spec
- https://render.com/docs/docker

## Deployment preparation after phases 01-08

1. Confirm `backend/requirements.txt`, `backend/app/main.py`, `frontend/package.json`, `frontend/package-lock.json`, `frontend/dist` build, production static serving, and server dependencies exist.
2. Run local backend tests; run frontend type-check and production build.
3. `docker build -t aquacompute:local .`
4. `docker run --rm -p 10000:10000 -e PORT=10000 aquacompute:local`
5. Visit `http://localhost:10000/` and request `http://localhost:10000/api/health`.
6. POST a real request using curl or Python: `{"seed":42,"job_count":300,"scenario":"typical"}` to `/api/compare` and assert valid computed output.
7. Set nonstandard `PORT=10001` and smoke-test using `-p 10001:10001`; this catches hard-coded port mistakes.
8. Confirm no server-side user data is required to persist.
9. Verify Blueprint config with Render CLI/schema validation if tool is installed; otherwise mark validation `NOT_VERIFIED` and examine manually.

## Deploy from GitHub using Render Blueprint

Only the user initiates these account actions:

1. Push all code and deployment files to the GitHub repository.
2. In Render, choose **New -> Blueprint** and connect the GitHub repo/branch.
3. Select the Blueprint pointing at root `render.yaml` and review the displayed service and **Free** plan before approving. Service names must be available in your workspace.
4. Deploy and watch build logs. If `npm ci` fails, verify committed lockfile. If Python fails, inspect backend requirement pins. If runtime fails, inspect `/api/health` and static path.
5. Open the generated `https://<your-service>.onrender.com` URL after it is actually known. Verify healthy API, real comparison response, frontend asset loading, seed reproducibility, exports, mobile layout, and disclaimers.
6. Copy the real verified URL to the README/resume. Never write an invented URL or claim it is deployed based only on a build.
7. Confirm cold-start user experience after idle. Consider a short "free demo may take time to wake" note in README.

## Troubleshooting checklist

| Problem | Likely cause | Check |
| --- | --- | --- |
| Docker copy fails for frontend lockfile | `package-lock.json` not committed | `npm install` and commit lockfile, then `npm ci` |
| Blank SPA | wrong built-assets directory or fallback route | `/` response, `/assets/*`, browser console, Docker copy path |
| `/api/compare` 404 | mismatch API route or SPA route order | FastAPI routes and openapi.json |
| Health fails | wrong `PORT`, binding to localhost or imports | process startup and `/api/health` |
| 502 / OOM | 512 MB free limit, too-heavy dependencies, runaway job count | memory, logs, lower caps and deps |
| Changes vanish | ephemeral local filesystem | remove local persistence expectation or use later managed database |
| App seems down | 15 min idle spin-down | retry after wake; don't promise instant load |
| Browser fetch fails | cross-origin URL or bad Vite proxy | use same-origin `/api/...` in production |
| Metrics change on retry | global RNG, mutable scenarios, nondeterministic sorting | seeded/local RNG and stable job ordering |

## Operational hardening

- Run one Uvicorn worker, log server errors without secret or raw user data.
- Limit job count, request body sizes and expensive work. Use low dependency footprint.
- Add a privacy-conscious README note that no accounts or submitted personal data are needed.
- Do not set up ping monitors only to evade free-tier idle behavior. Respect hosting terms and expectations.
- A later paid plan or storage service is optional, not a prerequisite for the resume-ready MVP.
