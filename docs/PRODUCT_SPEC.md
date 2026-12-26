# Using AquaCompute

The dashboard compares online placement policies across eight fictional US regions. Start with a single run and change one input at a time. The [scientific model](MODEL_SPEC.md) defines the assumptions behind each result.

## Configure an experiment

Choose 50–2,000 jobs, subject to the service cap, and an integer seed from 0 to 4,294,967,295. The defaults are 300 jobs and seed 42. Keep both fixed to isolate the effect of a scenario.

| Preset | What to investigate |
| --- | --- |
| Typical | Start with the base synthetic facility assumptions. |
| Heatwave | Increase PUE by 0.15 and multiply the on-site water intensity by 1.25 at every facility. |
| Scarcity | Multiply the modeled direct water intensity in Austin, Dallas and Phoenix by 1.5. This is a hypothetical consumptive proxy, not a measure of water stress. |
| Capacity | Halve each facility’s slots, rounding down with a minimum of one. Inspect resulting rejections. |

Local-first and water-aware run together. Enable **Multi-objective** to weight water, carbon, electricity cost and latency. Weights must be finite and nonnegative, with at least one positive. Use similar orders of magnitude because extreme ratios can lose precision. Changing a weight affects site ranking, never the accounting equations.

Select **Run comparison**. Editing the next experiment leaves the last completed run and downloads intact. **Reset** clears results and restores the server defaults.

## Read the results

1. Check completed job IDs. Equal counts alone cannot establish equal work. If the sets differ, inspect throughput and rejection reasons. Shared-job numbers describe a selected subset.
2. Read direct and grid-related consumption together. Compare electricity, carbon, electricity cost and modeled network latency. Check deadline compliance alongside the fraction of generated jobs served.
3. Select a fictional facility to inspect its inputs and assigned jobs. The diagram represents model regions, not a geographic network or live infrastructure.
4. Use the decision trace or search by job ID. Compare assignments across policies and inspect candidate constraints. Detailed previews cover the first arrivals, up to 50 per policy. Every job still has an outcome.
5. Open **Methodology** for equations and exclusions. Download JSON for the complete response or CSV for a row per policy and job. Downloads stay in the browser.

To replay through the API, POST the exported JSON’s `parameters` object to [`/api/compare`](API_SPEC.md). Compare the version fields and scenario hash before interpreting differences. Timing can vary. See [dashboard behavior](UX_SPEC.md) for formatting and accessibility.
