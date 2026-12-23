# UX, copy and presentation requirements

## Visual identity

Dispatch Blue uses warm off-white surfaces, dark ink and blue actions
(`#1466A3`). Keep controls in the desktop experiment rail and prioritize
the results column after submission. Use IBM Plex Sans for labels and
IBM Plex Mono for values, identifiers and axis ticks. Serve both locally.

## Dashboard hierarchy

1. AquaCompute header with compact section links and an explanation of the experiment before the first run.
2. Label results as synthetic estimates. Explain the illustrative inputs and modeling boundary in Methodology.
3. Scenario/seed/job-count controls and Run button.
4. Strong comparison panel: baseline and water-aware operational water liters split by direct/indirect, throughput parity status and warnings.
5. Charts for water and accepted jobs, facility allocations, with labeled units.
6. Selectable diagram of fictional centers; facility tooltip/detail includes PUE/WUE/GWI/capacity and data provenance.
7. Job decision explorer showing where each algorithm routed a job, why, and whether it was rejected.
8. Methodology section with equations, simplifying assumptions and GitHub link when available.
9. Download CSV and JSON actions that use genuine run data.

## States and accessibility

- First visit: example explanation without fabricated pre-run results. A static illustration labeled "example" is fine if clearly non-data.
- Loading: disable duplicate Run; use progress or spinner, not a fake percent.
- Error: plainly describe failed API request and give retry action.
- No improvement: show zero or negative improvement in neutral language, do not recolor to green.
- Nonparity: prominently display differing service levels and suppress blanket water-savings claim.
- Empty results and narrow screen: maintain readable data labels, stacked cards and scrollable table.
- Use semantic HTML, descriptive aria labels, keyboard focus, readable tooltip text, table headers, alt text, chart data available in text/table form, and reduced-motion preference.

## Content quality

Prefer "estimated operational water under this model" over "actual water used". Prefer "heuristic selected" over "AI predicted" because this v1 is a deterministic scheduler, not trained ML. No invented corporate branding, statistics, press mentions or source endorsements. Explain in plain English why water-efficient regions can be slower or constrained, with actual computed examples.

## Stage 05 implemented dashboard

Dispatch Blue retains the Stage 05 workflows. Baseline uses a rust square,
water-aware a blue circle and multi-objective a purple diamond. Repeat shapes
on the allocation rows, label the policies, and hatch grid-related water.
Use the same zero-based liters scale for all policies. Short segments can
omit overlaid text because the corresponding values remain in the water
accounting section and chart table.

Show a completed-ID warning before totals when a pair differs, then explain
each comparison separately. The compact resource table summarizes the detailed
table on larger screens. The trace and decision inspector share one selected
job. Trace choices come from the bounded previews and the current selection.
On phones, Run stays within reach while configuring. After submission, Edit
returns to the form. JSON and CSV are separate actions at every width.

Controls load real metadata, including defaults and any lowered service cap.
The API requires baseline + water-aware; those controls remain selected and
locked. Multi-objective selection and four raw weight inputs implement the user's
explicit Stage 05 extension of the earlier backend-only scope. The size slider and numeric job count share one value. Run and Reset are explicit; no
simulation or retry occurs automatically. Inputs are disabled during submission.

Draft settings never overwrite the last successful response's caption, hashes or
downloads. A change notice requests a new run; failure preserves and labels the
previous successful result. Invalid controls receive text errors and focus. Empty
service, zero denominators, negative/zero change and conditional matched subsets
have distinct explanations. The available backend/metadata state never implies a
verified Render deployment or real-world performance.

All three charts (stacked direct/indirect water, served/rejected jobs and facility
allocation) include native expandable table alternatives with keyboard-scrollable
regions. Each policy's metrics table includes IT/facility electricity, carbon,
USD cost, completion/rejection, conditional deadline compliance and generated-work
service rate, plus mean/p95/max network latency. Values are server fields; UI
arithmetic only scales bars, formats units/rates, joins rows and validates identity.
Two-decimal displays have at most 0.005 native-unit rounding error; small nonzero
values use <0.01 instead of a false zero. p95 latency remains the API nearest-rank
quantity. Full precision is preserved in exports.

The conceptual eight-node facility diagram does not claim geographic precision or
live connections. Region detail shows actual scenario PUE/WUE/grid intensity,
capacity and per-policy allocations. Job outcomes support ID search, rejection/
different-placement filters and ten-row pagination. A policy selector opens the
actual candidate availability, latency, completion, predicted liters, failures
and score from the bounded first-N trace. Missing previews are disclosed; no
explanation is invented. Hypothetical unchosen resources are never booked totals.

JSON is the complete displayed API response, including full inputs, all outcomes,
units, raw request, model/fixture/policy versions, assumptions, comparison basis
and trace disclosure. CSV is one row/job/policy with full-precision inputs/resources,
chosen facility assumptions, request parameters, hashes, provenance, service
parity/shared-job membership and preview counts. CSV omits full candidate traces
and full unchosen-facility/model-boundary records; retain JSON to archive those.
RFC 4180 quoting preserves commas/newlines; string cells that might be spreadsheet
formulas gain a leading apostrophe. Undefined values are blank, not false zeros.
Download filenames identify scenario, seed and experiment hash. No server storage.

Layout stacks at narrow widths; wide data tables scroll inside named focusable
regions. Native controls, labels, visible focus, skip link, text alternatives and
reduced-motion CSS are included. Automated axe/browser checks are bounded evidence;
manual screen-reader/cross-browser and full accessibility audits remain later work.

### Stage 05 final UX refinement — 2026-11-15

Comparison caveats use plain-language explanations, with original warning
identifiers in collapsed technical details and the unchanged JSON export.
An interpretation sentence distinguishes different completed-job sets, increased
water, no change, no completed work and a valid equal-workload modeled decrease.
It uses the API's flags/counts/change values; no percentage or scientific
quantity is recalculated. Undefined percentage labels explicitly refer to the
percentage, even when an absolute difference is available.

Mobile secondary labels are 12–13 px where previously approximately 9–11 px.
The existing layout/palette and metric formatting remain. Overflowing tables
show a visible swipe/scroll/keyboard hint, associated with the named focusable
scroll region; hints disappear when columns fit. Technical identifiers wrap
when expanded. The mobile introductory sentence also retains its word spacing.

### Stage 06 integration evidence

The layout, colors, interpretation rules and scientific calculations are unchanged.
`frontend/tests/e2e/comparison.spec.ts` exercises actual production API responses
through controls, metric tables, facilities, job traces, methodology, downloaded
JSON/CSV, replay and changed seed/preset/weights at desktop/tablet/mobile widths.
It verifies every exported resource/assignment row, policy totals, strict parity
and both sides of matched-job totals against the same response displayed by the UI.
Draft edits, retries and offline failures must preserve the earlier response's
downloads; Reset clears them. Maximum-size runs retain all outcomes in downloads
while the job table renders ten rows at a time.

Special negative/zero/no-service and different-ID cases run through the unchanged
engine and API in an isolated test-only server with invented inputs. The public
contract still accepts only the documented presets and bounds. No special fixture
seeds or failure switches exist in the production application. See
[INTEGRATION_REPORT.md](../harness/INTEGRATION_REPORT.md) for executed evidence,
measurement conditions and limitations. Full accessibility/release audits remain
separate gates.

### Stage 07 response-integrity checks

Echoed parameters must agree internally with top-level run identity; policy
versions and bounded trace metadata/counts/unique job IDs must be consistent.
Contradictions fail closed while preserving and labeling the earlier successful
response and its downloads. Coherent returned-run parameters remain the caption
source even when editable draft settings differ. No scientific formula, exact
value, design/layout/color or scheduler behavior changed. New real-API browser
checks cover keyboard details/filter/paging/policy controls and deliberately
corrupted typed response recovery; QA_REPORT.md records the overall blocked gate.
