# Stage 05: polished interactive React frontend using real data

Read `docs/PRODUCT_SPEC.md`, `docs/UX_SPEC.md`, `docs/API_SPEC.md`, `docs/MODEL_SPEC.md`, current API payload/tests and `harness/STATUS.md`. You are a product-quality frontend engineer and accessibility reviewer.

Build a usable, professional, responsive dark-mode dashboard that **really calls `/api/compare`**. Do not ship a fake mock-only simulation.

Must include: visible synthetic model disclaimer; scenario picker, job-count control and seed input; Run/Reset; intuitive loading/errors; comparable water KPI cards with direct/indirect split and units; a service parity indicator; two comparison charts and a facility allocation visualization; a compact eight-facility diagram or conceptual regional map, clearly non-real; an individual job decision inspector; methodology explanation (PUE/WUE/GWI equations and scope); real JSON/CSV export buttons after a run.

If model result shows fewer served jobs under one policy, **do not** show unqualified percent water savings; explain the throughput trade-off and matched comparison. If results show no benefit or negative benefit, show it honestly. Make tooltip copy precise. Never call the heuristic "AI-trained".

Use React TypeScript typed API client and robust parse/state handling. No hardcoded KPI numbers, animations claiming live telemetry, fake company logos, or empty buttons. Add responsive styling, accessible labels and chart-data table alternative, keyboard focus, appropriate contrast, and reduced-motion behavior. Keep performance reasonable.

**Cross-check:** trace at least one displayed KPI and facility/job decision from the API field back to the Python formula; verify numerical equality or rounding within documented display tolerance. Trace all user controls to actual request parameter changes. Run TypeScript checks and build, plus UI tests if practical. Test negative and nonparity UI states with controlled fixture responses. Record evidence and next `prompts/06_INTEGRATION.md`.
