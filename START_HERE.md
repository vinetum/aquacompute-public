# Original setup kit (historical)

**To run [AquaCompute](https://github.com/vinetum/aquacompute-public), start with the [README](README.md).** The original onboarding text below predates the application. Skip the upload and repository creation steps. For current verification and release decisions see the [release report](harness/RELEASE_REPORT.md).

---

## Original instructions for the starter repository

This is a **Codex instruction kit**, not yet the AquaCompute code. It contains 14 staged prompts, specs, tests to require, and deployment templates. Do **not** deploy the Dockerfile before Codex has written the backend and frontend.

## Step 1: Upload to GitHub

Create repository `aquacompute`. Extract `AquaCompute_Codex_GitHub_Kit.zip` locally. Copy **all files and folders inside** its `aquacompute-codex-starter/` folder to the repository root, including hidden `.gitignore`, `.dockerignore` and `.env.example`, then commit them. This should put `AGENTS.md`, `render.yaml`, `Dockerfile`, `README.md`, `docs/`, `prompts/`, and `harness/` at the top level.

## Step 2: Open the repo in Codex

Give Codex this exact first instruction:

> Read `AGENTS.md`, `GOALS.md`, `PLANS.md`, `docs/PRODUCT_SPEC.md`, `docs/MODEL_SPEC.md`, and `prompts/00_ORIENT_AND_PLAN.md`. Execute stage 00 exactly. Inspect the repo, create a concrete implementation plan in `harness/STATUS.md`, identify risks, then report the next prompt. Do not claim anything is already built.

## Step 3: Run one prompt at a time

Next message to Codex:

> Read and execute `prompts/01_FOUNDATION.md`. Implement the code, run available tests/build checks, fix failures, update `harness/STATUS.md`, and give a truthful PASS/FAIL/NOT_VERIFIED report. Do not stop after planning.

Then repeat with `prompts/02_SIMULATION_ENGINE.md`, `03_SCHEDULERS.md`, etc. through `10_RELEASE_AUDIT.md`. Full stage names are in `PROMPTS.md`. An independent audit is built into stages 07 and 08; a separate Codex conversation for stage 08 can improve scrutiny.

## Step 4: Deploy only after stages 01-09 actually pass

Use `docs/RENDER_GUIDE.md` to deploy the one-service Docker setup on Render Free, then run stage 10 against the **real** generated public URL. The app's synthetic water-savings metrics must not be marketed as actual water saved.

If a stage fails, use `prompts/12_FIX_AND_REVERIFY.md`. If Codex loses context, use `prompts/13_CONTEXT_RESTORE.md`.
