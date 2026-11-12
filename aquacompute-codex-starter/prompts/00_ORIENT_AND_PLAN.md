# Stage 00: orientation, plan and adversarial preflight

You are the lead software engineer and modeling reviewer for AquaCompute. **Do not implement application code in this phase**, because the job here is to make the subsequent build measurable and safe. Do not stop at generic suggestions.

Read: `AGENTS.md`, `GOALS.md`, `PLANS.md`, `docs/PRODUCT_SPEC.md`, `docs/MODEL_SPEC.md`, `docs/ARCHITECTURE.md`, `docs/TEST_PLAN.md`, `harness/STATUS.md`. Inspect actual repository contents and current Git status.

1. Identify whether this repo is prompt-kit-only or already contains implementation. Preserve existing code and report conflicts.
2. Cross-check the model, the API, Docker paths and UX acceptance rules. Identify contradictory requirements and propose minimal consistent solutions. Prioritize mathematical validity and fast release.
3. Create an actionable file-by-file build plan for stages 01 through 10 with dependencies, anticipated tests and scope boundary. Use `harness/STATUS.md`, optionally `harness/IMPLEMENTATION_PLAN.md`; do not clutter `AGENTS.md`.
4. State the chosen immutable job/facility data model, event-capacity algorithm, per-job metrics and cross-policy fairness strategy. Include a small hand-calculation example demonstrating direct vs indirect water without inventing facility measurements.
5. List exactly what will be omitted from v1 and how to prevent scope creep. Identify anticipated Render 512 MB CPU/memory/cold-start risks and mitigations.
6. Check that the scaffolded Dockerfile expects files stage 01 will create. Explain why rendering the React app from FastAPI is preferable for this MVP.
7. Write status evidence and explicitly mark any unverified external facts or testing.

**Gate:** The plan maps every acceptance requirement to a specific future code/test location. All hard contradictions are resolved or recorded as blockers. Do not claim software exists. The next stage is `prompts/01_FOUNDATION.md`.
