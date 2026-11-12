# Stage 09: Docker/Render free-tier release engineering

Read `docs/RENDER_GUIDE.md`, `docs/ARCHITECTURE.md`, `docs/TEST_PLAN.md`, `render.yaml`, `Dockerfile`, `harness/STATUS.md`, `harness/RED_TEAM_REPORT.md`. Check official Render docs if current web access is available; otherwise label plan/API terms as last verified in docs.

Objective: **make a deployable, tested one-service Render free-tier artifact**. Do not create or change the user's external account or incur costs without their explicit authorization.

1. Check Docker stages and paths against built frontend/backend. Runtime must contain Python and static assets, no Node runtime; one Uvicorn worker, dynamic `$PORT`, host `0.0.0.0`.
2. Ensure `render.yaml` Blueprint uses actual supported `type: web`, `runtime: docker`, `plan: free`, root Dockerfile, `healthCheckPath: /api/health`; remove any unsupported settings.
3. Keep runtime lean for 512 MB RAM and 0.1 CPU. Bound job counts, memory, HTTP size and compute; test upper bound with observed results.
4. Run `docker build`, `docker run`, HTTP smoke on `/`, JS/CSS asset request, `/api/health`, and `POST /api/compare` with generated actual data. Test nondefault `$PORT`.
5. Test graceful startup and restart: no database dependency or mutable server filesystem required, no secrets in build args, no hardcoded backend URL or inappropriate CORS.
6. Create user-friendly exact Render dashboard steps and a post-deploy checklist in README. If you cannot access Render, state **DEPLOYABLE_LOCALLY / RENDER_NOT_VERIFIED**, not "deployed."
7. Record actual build output, image size and smoke evidence. Update status. Do not invent deployment URLs.

**Gate:** Docker and API/static smoke tests pass locally, or mark `NOT_VERIFIED` if Docker unavailable. Follow with `prompts/10_RELEASE_AUDIT.md`; actual public deployment requires the user's Render action and subsequent verification.
