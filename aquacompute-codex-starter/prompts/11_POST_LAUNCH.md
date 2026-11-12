# Stage 11: upgrade without destabilizing the launched app

This prompt is for **after** a verified functional v1. Read `harness/RELEASE_REPORT.md`, `docs/ROADMAP.md`, user priorities and current test evidence. Do not expand features before first deployment unless specifically requested.

Pick ONE high-leverage improvement that clearly differentiates technical skills (e.g. seed-batch experiment comparisons, normalized multi-objective scheduler, more credible public data, better capacity scheduling, research sensitivity analysis). Evaluate it on scientific rigor, engineering learning, user value, extra hosting cost and scope. Do not merely add dashboards or decorative pages.

Document rationale and acceptance criteria in `harness/STATUS.md`. Implement the feature behind backward-compatible APIs, add tests and a comparison against the v1 release. Re-run scientific invariants, frontend/build, Docker smoke and deploy checklist. If the new feature makes water model less correct or resource footprint unsafe, revert it. Update resume only with validated outcomes and real improvements. Preserve a tagged/known-good v1 commit if Git permissions permit, without pushing unless authorized.
