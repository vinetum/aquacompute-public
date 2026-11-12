# Stage 01: buildable repository foundation

Act as a full-stack engineering implementer and skeptical reviewer. Read `AGENTS.md`, `GOALS.md`, `docs/ARCHITECTURE.md`, `docs/API_SPEC.md`, `docs/RENDER_GUIDE.md`, `harness/STATUS.md`; inspect the current plan and code. Stay within scaffolding and smoke tests.

Implement real sources, not pseudo-files:

- Backend package under `backend/app/`, `requirements.txt` pinned to compatible versions, executable `GET /api/health`, testable imports and safe JSON 404 for unknown API routes.
- Frontend TypeScript React/Vite/Tailwind or clean CSS (prefer low-dependency) with a minimally functional shell and placeholder "Not yet simulated" label rather than invented charts; `package-lock.json` committed; `npm run build` and type checking scripts.
- A same-origin production static-file serving path in FastAPI compatible with the root Dockerfile and frontend build. During local development use Vite proxy for `/api`.
- A working Docker multi-stage build, dependency lock strategy, sensible README local setup commands, `.env.example` handling and no secrets.
- Initial automated backend health/API smoke tests.

**Self-check A:** open and compare `Dockerfile` COPY paths against actually created files; ensure startup uses the runtime `$PORT` and one process. **Self-check B:** inspect bundle size/dependency count and avoid React SSR servers and heavyweight scientific stacks. **Self-check C:** check that unknown `/api/foo` yields JSON 404 and does not render SPA HTML.

Run actual backend tests, `npm ci`, TypeScript typecheck, `npm run build` and Docker build where tools are available. Repair actual failures, or document `NOT_VERIFIED` with exact reason. Add concrete findings to `harness/STATUS.md`.

**Gate:** buildable backend/frontend foundation and documented local commands; no false dashboard data. Next `prompts/02_SIMULATION_ENGINE.md`.
