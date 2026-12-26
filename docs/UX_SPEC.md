# Dashboard design and accessibility

## Visual identity

Dispatch Blue uses warm off-white surfaces, dark ink and blue actions
(`#1466A3`). Keep controls in the desktop experiment rail and prioritize
the results column after submission. Use IBM Plex Sans for labels and
IBM Plex Mono for values, identifiers and axis ticks. Serve both locally.

## Reading a run

Baseline uses a rust square,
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
Local-first and water-aware stay selected. Optional multi-objective controls expose four raw weights. The numeric job count and slider share a value. Run and Reset are explicit. Inputs are disabled while a comparison runs.

Draft settings never overwrite the last successful response's caption, hashes or
downloads. A change notice requests a new run; failure preserves and labels the
previous successful result. Invalid controls receive text errors and focus. Empty
service, zero denominators, negative/zero change and conditional matched subsets
have distinct explanations. The available backend/metadata state never implies a
verified Render deployment or real-world performance.

## Charts and exports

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

## Accessibility and error states

Layout stacks at narrow widths; wide data tables scroll inside named focusable
regions. Native controls, labels, visible focus, skip link, text alternatives and
reduced-motion CSS are included. Automated axe/browser checks are bounded evidence;
manual screen-reader and full accessibility audits remain later work.

Comparison caveats use plain-language explanations, with original warning
identifiers in collapsed technical details and the unchanged JSON export.
An interpretation sentence distinguishes different completed-job sets, increased
water, no change, no completed work and a valid equal-workload modeled decrease.
It uses the API's flags/counts/change values; no percentage or scientific
quantity is recalculated. Undefined percentage labels explicitly refer to the
percentage, even when an absolute difference is available.

Overflowing tables show a swipe, scroll and keyboard hint linked to the named focusable region. The hint disappears when all columns fit. Technical identifiers wrap when expanded. On larger screens the experiment rail scrolls independently of results.

The client checks the echoed parameters, top-level identity, versions, trace metadata and preview IDs before replacing a successful result. A contradictory response leaves earlier downloads available and labeled. The [browser tests](../frontend/tests/browser/) and [integration tests](../frontend/tests/e2e/) use the real API. A separate test-only server injects counterexamples and failures. Those inputs and hooks are absent from production.
