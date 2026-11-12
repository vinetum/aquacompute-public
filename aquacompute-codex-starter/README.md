# AquaCompute: Codex Launch Kit

**Goal:** Ship a real, public, technically defensible AquaCompute v1, then expand it. This repository initially contains **instructions, specifications, prompts and deployment scaffolding**, not a finished application. Codex will write the application into `backend/` and `frontend/` in subsequent stages.

AquaCompute models how routing hypothetical AI compute jobs across geographically distributed fictional data centers changes **estimated operational water consumption** subject to capacity, deadlines and network-latency constraints. It is an educational simulation, not actual data-center control or evidence of real-world water savings.

## Start here: GitHub + Codex

1. Create an empty GitHub repository, for example `aquacompute`.
2. Unzip this kit and upload **the contents of this folder to the root of that repository**, retaining directory structure. Upload the files, not the outer ZIP file. Alternatively clone the repository and copy these files in, then commit/push.
3. Open the connected repository in Codex (or locally with Codex in the repo root). `AGENTS.md` is the automatic repository guidance; the other Markdown prompts are **not** executed automatically.
4. Send the exact first Codex instruction:

   > Read `AGENTS.md`, `GOALS.md`, `PLANS.md`, `docs/PRODUCT_SPEC.md`, and `prompts/00_ORIENT_AND_PLAN.md`. Execute the instructions in `prompts/00_ORIENT_AND_PLAN.md`. Do not merely summarize the file.

5. Then send the following message **one stage at a time**, using the actual filename from the stage table below (for example `prompts/01_FOUNDATION.md`):

   > Read and execute `prompts/01_FOUNDATION.md` for the current phase. Inspect the current code and `harness/STATUS.md` first. Implement, test, self-review, fix critical issues, and update status with actual evidence. Do not stop after a plan.

   Exact filenames are in the stage table below. Do **not** paste every prompt into one Codex session at once. Each phase checks earlier work.
6. For any failed gate, run `prompts/12_FIX_AND_REVERIFY.md` with the failing phase and test evidence, then repeat the gate. For a new Codex session, run `prompts/13_CONTEXT_RESTORE.md`.
7. Once v1 passes its final audit, use Render Blueprint deployment as in `docs/RENDER_GUIDE.md`. **Only you** connect GitHub to your Render account and create the service. Codex can prepare code/configuration, but cannot assume your Render account actions succeeded.

## Phase sequence

| Order | Prompt | Output and cross-check |
| --- | --- | --- |
| 00 | `prompts/00_ORIENT_AND_PLAN.md` | Inspect, clarify implementation plan and acceptance tests |
| 01 | `prompts/01_FOUNDATION.md` | Generate scaffolding; verify Docker/build assumptions |
| 02 | `prompts/02_SIMULATION_ENGINE.md` | Deterministic jobs/facilities/accounting + invariant tests |
| 03 | `prompts/03_SCHEDULERS.md` | Baseline and water-aware policies + fairness tests |
| 04 | `prompts/04_API.md` | FastAPI contracts, validation, errors and tests |
| 05 | `prompts/05_FRONTEND.md` | Responsive React dashboard with real API data |
| 06 | `prompts/06_INTEGRATION.md` | End-to-end demo, downloads, method explanations |
| 07 | `prompts/07_VERIFICATION.md` | Regression, unit, accessibility, build, security and performance review |
| 08 | `prompts/08_ADVERSARIAL_REVIEW.md` | Independent skeptical review of science, code and claims |
| 09 | `prompts/09_RENDER_READINESS.md` | Production Docker image and Render verification |
| 10 | `prompts/10_RELEASE_AUDIT.md` | Final go/no-go and resume-ready proof |
| later | `prompts/11_POST_LAUNCH.md` | Carefully selected upgrades after launch |
| on failure | `prompts/12_FIX_AND_REVERIFY.md` | Root-cause remediation and retest |
| new session | `prompts/13_CONTEXT_RESTORE.md` | Rebuild state without relying on chat history |

## Directory map

- `AGENTS.md`: short, persistent Codex engineering rules.
- `GOALS.md`, `PLANS.md`: outcome and phase contract.
- `docs/`: product definition, quantitative model, architecture, APIs, UX, tests, Render and sources.
- `prompts/`: modular instructions to run manually in order.
- `harness/STATUS.md`: state tracked by Codex, initially `NOT_STARTED`.
- `Dockerfile`, `render.yaml`: production deployment scaffold, to be validated and adjusted during implementation.
- `.env.example`: safe sample configuration; not real secrets.

## v1 user journey

Open the live dashboard -> choose a scenario and job count -> run the same deterministic workload under baseline and water-aware schedulers -> compare **direct**, **indirect** and **total** modeled water, jobs served, deadline performance and latency -> inspect facilities and sample decisions -> export JSON/CSV results -> read methodology and assumptions.

## Explicit limits

No real customer workloads, physical water meters, paid APIs, user accounts, authentication system, durable experiment database, ML training, real-time weather, or production data center integration in v1. **No made-up improvements or guaranteed savings.** The initial eight sites and environmental values are synthetic and clearly labeled as such.

## Rendering/deployment notes

The Dockerfile is a **build template**, not a runnable finished product until Codex creates `frontend/` and `backend/`. The Render Free tier can spin down on idle, has limited CPU/RAM and ephemeral filesystem. Users export results locally instead of relying on a server database. See `docs/RENDER_GUIDE.md` and the current official documentation linked there.

## Source of truth

If documentation conflicts: scientific correctness and safety invariants in `docs/MODEL_SPEC.md` -> v1 acceptance rules in `docs/TEST_PLAN.md` -> `GOALS.md` -> product/architecture/UI docs -> individual prompts. Flag any conflict in `harness/STATUS.md`; do not silently invent a resolution.
