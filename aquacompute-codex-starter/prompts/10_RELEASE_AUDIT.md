# Stage 10: final factual launch audit and resume package

Act as release manager and interviewer. Read `GOALS.md`, `docs/TEST_PLAN.md`, `docs/MODEL_SPEC.md`, all test/review/deploy evidence and actual code. Do not trust previous claims without corroborating evidence.

Make one compact, complete report in `harness/RELEASE_REPORT.md`:

- Current state, choose exactly one: `NOT_READY`, `LOCAL_READY_NOT_DEPLOYED`, or `PUBLIC_DEMO_VERIFIED`.
- Feature acceptance check linked to evidence: real scheduling, constraints, identical generated inputs, synthetic labels, no fabricated savings, UI interactions, downloads, methodology, backend/TypeScript tests, Docker.
- CI/test commands with exact observed results; significant unverified items; known limitations and future backlog.
- If a **real user-provided or repo-configured public URL exists**, exercise HTML, assets, health and a real comparison over that URL and verify returns. Do not invent a URL, claim public verification from local tests, or fabricate a GitHub repo link.
- Practical instructions for deploying on Render if only local ready.
- A 60-90 second demo script grounded in verified app behavior, not predetermined results.
- 2-3 concise accurate resume bullets with tech stack and only verified metrics. Never claim actual liters of water saved, global optimality, live center controls or production integration.
- Three interview questions and model explanations covering model mathematics, scheduler, capacity fairness, deployment architecture, with caveats.
- Five immediately valuable follow-up tests/improvements, prioritized for impact.

If any high-severity issue remains, state NOT_READY and run `prompts/12_FIX_AND_REVERIFY.md`; do not publish "release complete." If locally verified but no Render proof, classify LOCAL_READY_NOT_DEPLOYED. Then only after release consider `prompts/11_POST_LAUNCH.md`.
