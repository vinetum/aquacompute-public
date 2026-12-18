# Roadmap after public release

## v1: Ship a credible demo first

The local app includes two required policies and an optional multi-objective
heuristic, eight fictional facilities, deterministic workloads, constrained
admission and operational water accounting. A single service hosts the React
dashboard and FastAPI backend. Downloads require no database. A live Render
comparison is still required to verify a public demo. See the [release audit](../harness/RELEASE_REPORT.md).

## v1.1: Technical credibility

- Larger edge-case test suite and multiple random seeds for sensitivity.
- Repeated-run experiment comparison with mean, dispersion, service-parity analysis and chart labels (all computed).
- Transparent model parameter editor and stronger method explanations.
- Compare alternative baseline policies and sensitivity to assumptions without cherry-picking.

## v1.2: Optimization depth

- Extend the user-authorized Stage 03 normalized greedy water/carbon/cost/latency policy with sensitivity research and Pareto evaluation; the initial backend score is now implemented, but a Pareto frontier is not.
- Optional queueing/retries and more realistic service-level constraints, validated capacity model.
- Robust benchmark with controlled seeds, measurable algorithm runtime and increased workload sizes.

## v2: Research credibility

- Carefully sourced public grid, weather, cooling and facility characteristics with documented boundaries; never confuse public region-level data with actual private facility measurements.
- Optional workload traces, input provenance, reproducibility packages and uncertainty intervals.
- More sophisticated online scheduling/optimization with transparent baseline comparisons and statistical evaluation.

## Optional hardware extension

A Raspberry Pi sensor demo could illustrate cooling controls, but must not claim that a small closed-loop circulation system *consumes* water unless there is an actual consumption measurement/model. Keep software simulation and hardware experiments scientifically distinct.

## Prioritization rule

Add upgrades only when they improve demonstrable engineering depth, experimental validity, or interview explainability. New projects and internship applications should not be blocked by speculative features.
