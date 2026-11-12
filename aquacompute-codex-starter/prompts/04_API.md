# Stage 04: robust FastAPI contract and scientific output

Read `docs/API_SPEC.md`, `docs/MODEL_SPEC.md`, `docs/ARCHITECTURE.md`, `docs/TEST_PLAN.md`, current models/policies and `harness/STATUS.md`. Build the HTTP interface around actual Python calculations.

1. Implement `GET /api/health`, `GET /api/metadata`, `POST /api/compare` with validated Pydantic inputs, bounded job count, allowlisted scenarios, safe errors and reproducibility metadata. Keep unknown `/api/*` JSON 404.
2. Generate the job scenario **once** per compare call; run both policies independently on identical frozen inputs; aggregate and serialize real numerical results.
3. Return typed quantities with units, two policy summaries, facility allocation data, bounded decision records, trace details and fairness warnings. Frontend must be able to distinguish policy-specific work completed.
4. Include modeled direct/indirect water separately, service parity, matched-job count and matched totals; return null/typed status when unqualified headline savings is not meaningful.
5. Keep response reasonable for 2,000 jobs. Prefer bounded UI preview with an explicit export representation. Avoid external calls or persistence.
6. Write tests for 200 health/metadata/compare, deterministic repeated requests, invalid/oversized/NaN inputs, reconciled metrics, response schema and proper 404/error responses.

**Adversarial review:** compare a known hand fixture through the API and through the lower-level calculation code. Flag any divergent water totals, missing scenario provenance, or false service parity. Ensure Python scientific output does not rely on frontend formulas.

Run tests and report exact outcomes in status. Gate fails if any chart-facing field is fabricated or API returns 500 on typical invalid request. Next `prompts/05_FRONTEND.md`.
