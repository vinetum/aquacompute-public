# UX, copy and presentation requirements

## Visual identity

Professional engineering product, not a generic AI landing-page template. Dark charcoal/navy backgrounds, restrained cyan/teal accents for environmental metrics, neutral white text, accessible alert contrast, compact data cards, spacious chart labels. Avoid empty decorative features or random fake activity animations.

## Dashboard hierarchy

1. Header "AquaCompute" and clear subtitle "Explore water-aware scheduling in a synthetic data-center network".
2. Top persistent notice "Illustrative data. Simulated, not measured water consumption."
3. Scenario/seed/job-count controls and Run button.
4. Strong comparison panel: baseline and water-aware operational water liters split by direct/indirect, throughput parity status and warnings.
5. Charts for water and accepted jobs, facility allocations, with labeled units.
6. Selectable diagram of fictional centers; facility tooltip/detail includes PUE/WUE/GWI/capacity and data provenance.
7. Job decision explorer showing where each algorithm routed a job, why, and whether it was rejected.
8. How It Works / methodology accordion with equations, simplifying assumptions and GitHub link when available.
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
