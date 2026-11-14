# Outcomes, constraints and boundaries

## North star

A stranger can visit a public AquaCompute URL, understand the simulated environmental trade-off, adjust parameters, run two real reproducible scheduling algorithms, inspect clearly labeled results and reproduce the comparison. The creator can explain the model, code and limitations in a technical interview.

## Phase 1: launchable MVP

- Single public website deployed using one low-resource Render Docker web service.
- Python simulation with seeded workload generation, eight illustrative US-based facilities, strict capacity/latency/deadline constraints.
- Baseline locality-first vs water-aware (operational direct + indirect) scheduling using **the same workload**.
- Stage 03 user-authorized extension: also implement a normalized water/carbon/
  cost/latency greedy policy in the backend library, using the same inputs and
  fairness safeguards. Equal normalized weights are illustrative, not optimal. The Stage 05 user
  request also exposes that existing policy through optional dashboard controls.
- Honest accounting for IT energy, PUE-based facility energy, site WUE water, indirect grid-water consumption, carbon, optional estimated energy cost, throughput and latency.
- React/TypeScript UI with scenario presets, sliders, facility list/map-style schematic, chart comparisons, job-level explanations, synthetic labeling, downloads and readable methodology.
- Responsive, accessible, clean dark dashboard with useful loading/error/empty states.
- Integration and regression tests, documented assumptions, deterministic reruns, deployable Docker image, GitHub README, public demo walkthrough.

## Non-goals before first public launch

- Authentic facility-specific parameters, external weather APIs, proof of actual resource savings, real jobs, real hardware, live telemetry.
- Pareto frontier/research optimization, sophisticated queuing, liquid cooling digital twins, machine learning prediction, multi-user accounts, production persistence, background workers. The earlier deferral of all multi-objective work is superseded only by the explicit Stage 03 backend extension above.
- Seven complex product pages. Prefer one excellent dashboard with compact methodology and detail views.

## Success conditions

1. `GET /api/health` returns a bounded, healthy response.
2. A fresh browser can load the compiled frontend and run a simulation end to end.
3. Two policies on the same seed have the same generated job identities and inputs; metrics are reconciled to per-job totals.
4. Mathematical invariants and adversarial inputs are verified with automated tests.
5. User sees honest caveats and differences in work completed, not unsupported guaranteed savings.
6. Docker builds and runs in a way consistent with Render Free constraints.
7. Resume statements correspond to actual code and successful proof.

## User priority

Launch fast without faking correctness. Further features are incremental after the deployment and resume-ready milestone.
