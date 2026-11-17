# AquaCompute v1 product specification

## Positioning

**AquaCompute**: An interactive educational tool for studying whether workload placement among fictional US data centers can reduce modeled water consumption while meeting service constraints. Tagline: *Smarter computing, less water? Test the trade-offs.* The question mark is intentional: savings are not guaranteed.

Audience: student recruiters, judges, undergraduate researchers, software engineers and technically curious visitors. The product should be impressive but explainable in under two minutes.

## Core questions

1. What is the difference between a baseline routing decision and a water-aware routing decision?
2. How do PUE, WUE and grid-water intensity affect estimated consumption?
3. Do placement decisions change completion rates, latency, carbon or energy use?
4. How sensitive are conclusions to assumptions and model constraints?

## v1 scope: one compelling vertical slice

Stage 03 scope update requested by the user: the backend comparison library now
includes a third normalized multi-objective greedy policy (water/carbon/cost/
latency). This supersedes its original post-launch deferral for the backend only.
Stage 04 exposes it through the existing comparison contract. The Stage 05 user
request explicitly extends the dashboard to optional multi-objective selection
and weight controls. This does not add a Pareto frontier or research optimization.
MODEL_SPEC section 10 defines weights, normalization and comparison caveats.

### Screen 1: Dashboard (may be a single-page app with sections/tabs)

- Strong title and 2-sentence description. Above the fold: seed, scenario, total jobs, Run Comparison button.
- Results summary: baseline vs optimizer total *modeled operational* water, direct vs indirect breakdown, relative difference when comparable, jobs assigned/rejected, service parity indicator, and at least one latency or carbon metric.
- Clear visible banner: "Synthetic scenario. Illustrative facility data. Not measured water savings."
- Charts: side-by-side stacked water totals (direct + indirect), jobs served, allocations by facility. Optional scatter showing latency/water trade-off if real computed values exist.
- Interactive eight-site network diagram or lightweight US map approximation with labels and facility data. It must not imply actual center ownership or real site location. A diagram is acceptable in v1, avoiding tile-map API dependencies.
- Decisions inspector: table of a sampled or filtered set of jobs with baseline assignment, optimized assignment, capacity/latency eligibility, modeled liters, and "why chosen" text based on algorithm decisions.
- Summary methodology card and collapsible technical equations; link to open-source GitHub repository when actual URL is known.
- Buttons: Run, Reset, Download JSON, Download CSV, Show Methodology. If no data has run, disable exports rather than producing fake files.

### Inputs

- Scenario: `typical`, `heatwave`, `scarcity`, `capacity` (distinct **synthetic** presets). A parameter preset must affect real simulation inputs, not just visual labels.
- Job count: default 300, adjustable 50 to 2,000 for web MVP (server rejects more than its configured max).
- Random seed: deterministic integer; default e.g. 42.
- Optional toggle: include electricity-related indirect water in optimizer objective, default ON; if implemented, label it clearly and test both modes. Otherwise optimize total direct + indirect water only.
- Optional capacity/latency sliders only if their effect is real and verified.

### Response behavior

- Show loading and timeouts, human-readable invalid-input messages, retry actions, reset to defaults, and helpful empty states.
- Use the same generated jobs and facility conditions for both policies.
- Never imply estimated differences are observed physical savings. Show N/A or explanatory warnings if percent change is scientifically misleading.
- Show rejected jobs explicitly and note differences in service quality.
- All outputs must be from API results; no precomputed chart values masquerading as a simulation.

## Fictional geography and dataset

Eight *illustrative* regional facility records with city-level coordinates: Dallas, Austin, Northern Virginia, Portland, Phoenix, Chicago, Atlanta, San Jose. Names identify **model regions**, not actual facilities. Set synthetic WUE/PUE/grid-water intensity/capacity/carbon values inside version-controlled fixture data with a provenance field of `synthetic_illustrative`. Do not present any illustrative figures as verified real-world benchmarks.

Workloads comprise randomly generated but reproducible jobs with origin, arrival time, runtime, deadline, slot requirements, energy, and maximum network latency. No personal data or external APIs required.

## Non-functional requirements

- Works on mobile and desktop with accessible labels, sufficient contrast, keyboard navigation and usable chart legends.
- First meaningful UI paints from a compiled static frontend; simulation API typically responds within reasonable demo latency for default 300 jobs on local equipment. Measure; do not invent performance claims. On Render Free, test the real deployment before promising speed.
- Bounded CPU/time, capped request bodies and concurrency. No expensive optional scientific libraries required for MVP.
- Stable API error envelope with clear status; no leaking server traces.
- README includes local setup, tests, model equations, limitations, and live URL once proven.

## Release demonstration, 90 seconds

1. Introduce fictional multi-region workload routing problem.
2. Pick a scenario and a seed, click Run.
3. Show actual two-policy differences and simultaneous service/latency results.
4. Click a job to explain the actual placement choice and constraints.
5. Download a result; demonstrate same seed produces same output.
6. End with the limitations banner and open-source repository link.

## Later features, not MVP blockers

Full seven-page research suite; advanced multi-objective/Pareto research beyond the Stage 03 greedy policy, experiments over repeated seeds, real external climate datasets, uncertainty intervals, batch-analysis interface, larger 10,000-job runs, optional Raspberry Pi connection, reference benchmark traces, additional water-scarcity analysis. See `docs/ROADMAP.md`.
