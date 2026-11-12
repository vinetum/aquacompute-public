# Codex command index

These are **prompt files**, not auto-executing workflows. In Codex use: `Read and execute prompts/00_ORIENT_AND_PLAN.md` first, then the prompt below each time. `AGENTS.md` is the persistent instruction file Codex loads automatically for the repo.

| Stage | File |
| --- | --- |
| 00 Orientation | `prompts/00_ORIENT_AND_PLAN.md` |
| 01 Scaffold | `prompts/01_FOUNDATION.md` |
| 02 Simulation | `prompts/02_SIMULATION_ENGINE.md` |
| 03 Scheduling | `prompts/03_SCHEDULERS.md` |
| 04 API | `prompts/04_API.md` |
| 05 UI | `prompts/05_FRONTEND.md` |
| 06 Integration | `prompts/06_INTEGRATION.md` |
| 07 QA | `prompts/07_VERIFICATION.md` |
| 08 Independent review | `prompts/08_ADVERSARIAL_REVIEW.md` |
| 09 Docker/Render | `prompts/09_RENDER_READINESS.md` |
| 10 Release audit | `prompts/10_RELEASE_AUDIT.md` |
| 11 Iteration | `prompts/11_POST_LAUNCH.md` |
| 12 Repair | `prompts/12_FIX_AND_REVERIFY.md` |
| 13 New session | `prompts/13_CONTEXT_RESTORE.md` |

After each stage, inspect its report and confirm a PASS before sending the next. If it failed, run stage 12 for the defect, then rerun the original stage's checks. Separate Codex sessions can be used for stages 07 and 08 to encourage a fresher critical review.
