# Scientific and simulation model contract

**This is the highest-priority implementation specification.** AquaCompute v1 is a transparent synthetic educational discrete-event scheduling model. It is NOT a calibrated physical cooling model or a claim that specific real data centers use these quantities of water.

## 1. Units and accounting boundaries

| Variable | Meaning | Unit |
| --- | --- | --- |
| `E_IT,j` | IT electric energy consumed by job j (all facilities assumed equal for v1) | kWh |
| `PUE,i` | Facility-wide energy / IT energy for facility i | dimensionless, >= 1 |
| `WUE,i` | Modeled direct site **consumptive** water / IT electricity (synthetic constant; see caveat below) | L/kWh IT |
| `GWI,i` | Electricity-generation water consumption intensity for region i | L/kWh facility electricity |
| `CI,i` | Grid carbon intensity for region i | kg CO2e/kWh facility electricity |
| `Price,i` | Electricity cost assumption | USD/kWh facility electricity |
| `L_ji` | Estimated request/network latency from job j origin to facility i | ms |
| `arrival_j`, `duration_j`, `deadline_j` | Job timeline | minutes after simulation start |
| `slots_j`, `capacity_i` | Requested and total concurrent slot capacity | integer slots |

Key formulae, **per accepted job j assigned to site i**:

```text
FacilityEnergy_ji_kWh   = E_IT,j_kWh * PUE_i
DirectWater_ji_L        = E_IT,j_kWh * WUE_i_L_per_kWh_IT
IndirectWater_ji_L      = FacilityEnergy_ji_kWh * GWI_i_L_per_kWh_facility
TotalOperationalWater_L = DirectWater_ji_L + IndirectWater_ji_L
Carbon_ji_kgCO2e       = FacilityEnergy_ji_kWh * CI_i_kgCO2e_per_kWh
ElectricityCost_ji_USD  = FacilityEnergy_ji_kWh * Price_i_USD_per_kWh
```

Sum per-job quantities to facility and strategy totals. These are **modeled operating** quantities only, based on synthetic constant intensities. Exclude capital embodied impacts, water withdrawals versus water consumption, time-varying cooling dynamics, regional supply-chain effects, network transport energy, job migrations and rebound effects. All boundaries must appear in the UI and README. Direct site WUE is not multiplied by PUE. Indirect grid water uses **facility** energy and must not be double counted inside WUE. **Terminology caveat:** published WUE is generally defined using site water *usage*; that may not align exactly with consumptive water accounting across facilities. For this synthetic MVP, explicitly define `wue_l_per_kwh_it` as an assumed on-site consumptive-intensity proxy. Do not insert published WUE figures as if they were proven consumption rates without reconciling their measurement boundaries.

## 2. Data schemas and validation

### Facility

- `id` stable string, `region_label`, `latitude`, `longitude`, `capacity_slots` positive integer.
- `pue >= 1`, `wue_l_per_kwh_it >= 0`, `grid_water_l_per_kwh_facility >= 0`, `carbon_kg_per_kwh_facility >= 0`, `usd_per_kwh_facility >= 0`.
- Values finite, non-NaN, non-infinite. Explicit `data_provenance="synthetic_illustrative"`.
- All sites are fictional regional examples. Store in version-controlled fixture, not external proprietary data.

### Job

- `id` stable unique, `origin` lat/lon or identified synthetic region, `arrival_min >= 0`.
- `duration_min > 0`, `deadline_min > arrival_min`, `energy_it_kwh > 0`, `slots_required >= 1`, `max_network_latency_ms >= 0`.
- Optional eligible site IDs, if present must reference existing sites. Jobs should be independent, nonpreemptive and assigned to one facility or explicitly rejected.
- `completion_min` only for accepted jobs and never before arrival. No double assignment.

### Request

- `seed` integer in documented bounded range, `job_count` within 50..2,000; scenario one of documented presets.
- Validate before simulation; invalid input yields 422 or 400 with safe, useful messages, not 500.
- No arbitrary user-supplied executable content or unbounded facility/job arrays.

## 3. Deterministic workload generation

Use a local seeded Python RNG object, not shared global RNG. Job generation and scenario environment construction occur **once** per comparison and are immutable inputs to both strategies. For a fixed seed/scenario/job count, generated jobs and sites remain the same, regardless of algorithm. Ensure stable ordering by `(arrival_min, job_id)` and deterministic tie-breaking on facility IDs.

Presets must change real parameters while preserving deterministic generation. Record a canonical `scenario_hash` or sorted serialized input identity (or include complete input parameters) for reproducibility. `scenario_version` identifies synthetic fixture revision.

## 4. Model time, capacity and feasibility

This is an **online arrival-time scheduler with no queue** in v1. Process each job in arrival order. Before each arrival, release occupied capacity of all previously accepted jobs whose completion time is at or before the new arrival. For each candidate site:

- Region is eligible (if eligibility constraint exists).
- `slots_required <= current_available_slots` at the arrival time.
- `estimated_network_latency_ms <= job.max_network_latency_ms`.
- Predicted completion = `arrival_min + duration_min + (latency_ms / 60000)` <= `deadline_min`.
- The job is not admitted before arrival. If no site passes all checks, mark it rejected with a consistent reason, and assign no energy/water/carbon.

For accepted jobs, reserve slots until predicted completion (the explicit simplified duration + network transit approximation); advance them when completion is reached. Never exceed site capacity. Do not quietly queue/delay failed jobs. Record synthetic network latency; do not portray its distance formula as measured internet latency. Suggested deterministic approximation: `latency_ms = 10 + 0.02 * great_circle_distance_km` with a provenance caveat. Change formula only with documentation and tests. All jobs are identical CPU/GPU slot abstractions with no memory/network congestion dynamics.

## 5. Algorithm contracts

### `local_first` baseline

For each arriving job, apply the same feasibility rules over that policy's independent capacity state and choose the site with lowest modeled network latency; tie-break by `facility_id`. It is not random and does not consider water in the objective. Actual candidate sets may diverge after earlier policy assignments.

### `water_aware` optimization

Under those same feasibility rules and its own capacity state, minimize **predicted total operational water for that specific job**:

```text
score_L(j,i) = E_IT,j * WUE_i + (E_IT,j * PUE_i * GWI_i)
```

Choose lowest predicted water, tie-break by lower network latency, then facility ID. This is an **online greedy heuristic** with no global optimality claim. It may yield worse aggregate outcomes or completion than baseline because assignments change future availability. It has no advance knowledge of future jobs.

Both algorithms use the same arrivals, job attributes, site capacities, latency model and constraints. Reject jobs with no feasible site, do not count water for rejected jobs, report why candidate facilities fail. Preserve deterministic explanation traces for individual jobs.

## 6. Honest comparison when completed work differs

**Critical:** A policy that serves fewer jobs can have lower total liters for a trivial and misleading reason. Dashboard and exports must include:

- `jobs_generated`, `jobs_accepted`, `jobs_rejected`, `acceptance_rate` per policy.
- `it_energy_served_kwh`, totals for water components, facility electricity, carbon, modeled cost and latency, and water per completed IT kWh where nonzero.
- `shared_job_count` and the total modeled liters for **exact job IDs accepted by BOTH policies**, evaluated under each policy's respective assignment. This is a matched-job comparison, not an unbiased counterfactual estimate for identical full service.
- `service_parity` when job-ID sets are equal (strict parity), not just counts equal.
- If not in strict parity, the UI must NOT headline aggregate "water saved" as though equal work was completed. Present "different throughput / compare with care" with total/matched values and throughput differences.
- For strict parity only: `water_difference_l = baseline_total_l - optimizer_total_l` and `water_change_pct = 100 * (baseline - optimizer)/baseline` if baseline > 0. A negative number means optimizer uses more. If baseline == 0, percentage is N/A; never divide by zero.
- For nonparity, it is acceptable to show matched-job percent change if matched baseline > 0 **explicitly labeled** "shared completed jobs only" with number of shared jobs.
- No hardcoded target like 30%, no forced favorable sample seed, and identical-site control should not manufacture a water advantage.

## 7. Required correctness tests

1. Known single-job hand calculation of direct/indirect/carbon/cost with nontrivial PUE; assert exact unit semantics up to floating tolerance.
2. Same seed -> identical data and scheduler outputs, including stable serialization ordering.
3. Different seed generally changes generated inputs (without requiring it in every particular random pair).
4. Site capacity never exceeded across overlapping job durations; release at exact end time.
5. Deadline, latency and site eligibility enforced; infeasible jobs rejected with zero booked resource use.
6. Both schedulers evaluated against the same generated input snapshot. No cross-run mutation.
7. A fixed small fixture where `local_first` selects nearby site and `water_aware` selects water-efficient site; show math and reasoning.
8. Identical facility intensities and comparable latency controls must not invent a false water reduction.
9. Sum job metrics == aggregated per-site == aggregated policy metrics.
10. If service parity fails, verify no misleading savings headline or number is exposed in API/view.
11. Zero baseline, extreme values, one facility, all sites full, exact tie, very short deadline, invalid `NaN`/infinity and upper-limit job count handled safely.
12. Percent changes are calculated from actual server results, not sample screenshots or frontend estimates.

## 8. Source and uncertainty guidance

DOE describes PUE = total facility energy / IT equipment energy; WUE = site water usage / IT equipment energy, with L/kWh units. These formal annual metrics motivate our simplified constant job-level estimates, **which are model assumptions rather than measured job-level telemetry**. See `docs/SOURCES.md`. A future version can introduce uncertainty bands and genuine published dataset assumptions, clearly distinguished from facility facts.

## 9. Stage 02 implemented synthetic assumptions (`synthetic-v1`)

`backend/app/simulation/` implements input generation, geometry, capacity and
accounting primitives. It does not select a site or compare scheduling policies.
Stage 03 adds separate policies/comparison modules described in section 10;
the Stage 02 primitives and synthetic input version remain unchanged.
These invented distributions provide heterogeneous durations, parallelism and
energy consistent with runtime; they are not calibrated real AI workload traces.

- Generator accepts strict integer seed 0..4,294,967,295 and count 50..2,000
  (defaults 42/300). Booleans, strings and float integers are rejected.
- Eight fictional regions are in `fixtures.py` as frozen Facility records;
  geographic Location records nest in jobs/sites. All carry or inherit explicit
  `synthetic_illustrative` provenance. The numeric fixture values are invented,
  including prices, and must never be attributed to real operators or sources.
- A local `random.Random(seed)` draws each origin from the eight model regions,
  with independent +/-0.5 degree lat/lon jitter. Arrivals are uniform in
  [0,120] minutes, rounded to six decimals. Jobs then sort by arrival and ID.
- A 65%/30%/5% mixture draws short/batch/long jobs: durations uniformly 1..5,
  5..30, 30..90 minutes respectively, rounded to six decimals. Corresponding
  equal-probability slot choices are (1,2), (2,4), (4,8). These are probabilities,
  not guaranteed sample proportions. Slots are generic CPU/GPU abstractions.
- IT energy = duration_min / 60 * requested_slots * assumed per-slot power,
  where power is uniformly 0.2..0.8 kW. There is no site-dependent IT efficiency,
  idle energy or extra energy for the synthetic network-transit interval.
- Deadline = arrival + duration + slack. Ten percent of draws use tight slack
  uniformly 0.00005..0.001 minutes as explicitly artificial admission stress
  cases; other slack is uniform 0.1..15 minutes. Latency limits are drawn equally
  from 20,50,100,150 ms. Infeasible jobs are permitted inputs and must be rejected.
- Generated jobs have unconstrained optional eligibility (`None`). Internal
  custom fixtures exercise eligibility subsets, including empty tuple (no site).
  Unknown eligible IDs are rejected by Scenario validation.

### Four reproducible presets

For a fixed seed/count, every preset uses identical jobs and different facility
conditions, making assumption changes visible without changing the sampled work.

| Preset | Exact synthetic transform from base fixture | Interpretation |
| --- | --- | --- |
| typical | None | Illustrative reference, not measured typical conditions |
| heatwave | Every PUE +0.15; every WUE proxy *1.25 | Assumed cooling penalty, not a temperature/cooling physics model |
| scarcity | WUE proxy *1.5 at Austin, Dallas, Phoenix; other fields unchanged | Hypothetical cooling-operation change under scarcity; NOT multiplication by a water-stress index |
| capacity | Every capacity halved with floor and minimum 1; intensities unchanged | Synthetic constrained-capacity experiment |

### Engine and accounting interface

Construct `CapacityEngine(scenario)` on one frozen snapshot. `next_job` is in
stable arrival order; `evaluate_next()` releases previous completion events and
returns every site's capacity, latency, predicted completion and all failed
constraints in a stable order. `decide(facility_id)` admits a caller-specified
feasible site; `decide(None)` is permitted only when no candidate is feasible.
The engine performs no locality/water ranking or arbitrary discretionary drops.
Each future policy gets its own engine on the same Scenario; actual candidate
sets can diverge due to different prior assignments, while feasibility rules
remain identical. Candidates are ordered by site ID, not by an objective score.

Capacity uses half-open occupied intervals [arrival, completion), including the
specified transit approximation. Per-site completion heaps release at `<=` the
next arrival, including simultaneous completions. `job_status()` distinguishes
not_arrived, pending, running, completed and rejected at the current model clock.
`finish()` requires all arrivals decided and then drains completions. No finite
reporting horizon, queuing, cancellations, retries, migration or preemption exist.

ResourceUsage books full-run modeled quantities at admission; it is not a
meter or an elapsed-time integration. Rejections have no site/completion and zero
resource use. Derived quantities/aggregates must remain finite; extreme numeric
overflow raises ValueError before capacity is reserved. Custom input timelines
too extreme to represent a positive duration in floating point are also rejected.

`aggregate_outcomes(outcomes, scenario)` requires exactly one outcome for every
declared job with the original inputs; it rejects partial/mutated/duplicate rows,
unknown sites and resource values inconsistent with the job/site equations.
Stage 07 also independently validates per-site half-open capacity intervals and
requires outcome latency to match the modeled job/site geometry. Manually
constructed impossible reports are rejected; valid engine-produced results and
all scientific input constants, equations and policy tie rules are unchanged.
It returns per-site and overall totals, throughput, water per served IT kWh,
accepted-job mean/p95/max latency. p95 uses nearest rank (`ceil(0.95*n)`), and
empty latency/zero-energy ratios are None, never NaN or fabricated zeros.
It does not compute water savings or policy parity; those belong to Stage 03.

Canonical JSON sorts keys and site/arrival/eligibility ordering, prohibits NaN,
and includes seed, all job/site inputs, assumptions, version and provenance.
Its SHA-256 is `scenario_hash`. Job IDs are unique within a scenario; the hash
namespaces the experiment. Reproducibility is verified in the pinned Python
environment, including different Python hash seeds; identical floats across all
future Python/libm versions are not promised. Change the scenario version when
fixture/distribution/model assumptions change. Python metadata does not claim
fixture accuracy or uncertainty bounds.

Tests use independently derived cases: 2 IT kWh / PUE 1.5 / WUE 0.4 / grid 0.2
gives 3 facility kWh, 0.8 direct L, 0.6 indirect L, 1.4 total L. PUE does not
scale direct water. Lower WUE 0.1 with grid 2 gives 6.2 total L, versus WUE 1
and grid 0.1 giving 2.3 total L. These are arithmetic fixtures, not measurements.
Numerical comparisons use explicit tolerances (typically 1e-12 in the relevant
kWh/L/kg/USD unit; geometry tolerances are stated in km); engine admission uses
actual <= bounds without a hidden capacity or deadline tolerance.

## 10. Stage 03 policies and fair comparison (`online-greedy-v1`)

The user explicitly requested normalized multi-objective scheduling in Stage 03,
superseding its original post-launch deferral. All three implemented policies are
deterministic **online greedy heuristics**, with no future-job knowledge, queue,
global-optimality proof or guaranteed environmental benefit. Stage 04/05 HTTP/UI
functionality is not included.

`compare_scenario(snapshot, weights)` runs all three on the **same frozen Scenario**,
creating a fresh CapacityEngine for each. `run_comparison(seed,count,scenario,weights)`
generates exactly one snapshot and delegates. Job arrival/IDs, eligibility,
capacity limits, geometry, deadlines and resource equations are identical across
runs; occupied capacity and thus feasible candidate sets can differ over time.

| Policy | Current-job objective | Exact tie order |
| --- | --- | --- |
| local_first | minimum feasible synthetic network latency in ms | facility ID |
| water_aware | minimum feasible direct + indirect modeled liters, via existing accounting | latency, facility ID |
| multi_objective | minimum feasible weighted normalized water/carbon/cost/latency score | latency, facility ID |

### Multi-objective definition

For each arriving job and each **currently feasible** site, compute the raw vector
`(total_water_L, carbon_kg_CO2e, electricity_cost_USD, latency_ms)`. For each
dimension k let lo/hi be its min/max over those feasible candidates only:

```text
n_k = (x_k - lo_k) / (hi_k - lo_k), if hi_k > lo_k; otherwise 0
score = sum_k normalized_weight_k * n_k
```

Weights are nonnegative finite numbers, never booleans/strings, with at least one
positive weight. Divide by the largest weight before normalizing their sum to
avoid overflow for large finite inputs. Default raw weights `(1,1,1,1)` yield
`(.25,.25,.25,.25)` in water/carbon/cost/latency order. A single feasible site or
constant dimension has normalized value zero. Infeasible sites never influence
ranges or ranking and have no objective score or predicted resource record.
Zero weight omits an objective from the weighted sum, not from accounting.

This score is dimensionless, **not liters or a water-stress measure**. IT and
facility energy are reported but are not extra score dimensions. Per-arrival
min/max scaling avoids mixing physical units; it depends on the candidate set,
can exhibit rank reversal when alternatives change, and does not make scores
comparable across jobs/runs. Weights express subjective preferences, are not
learned, and equal weights do not establish any scientific optimal trade-off.
No sum of scores is marketed as an environmental benefit or Pareto frontier.

Binary64 arithmetic does not preserve arbitrarily small relative weights. For
example, raw water `1e-300` and carbon `1e300` normalize to water `0` and carbon
`1`. If carbon is constant across candidates, the lost positive water preference
can change the winner to the latency tie-break. Use weights of comparable scale;
inspect returned normalized weights. This numerical limitation is reproduced in
`backend/tests/test_red_team.py`; no exact-arithmetic preference guarantee is made.
Changing validation or ranking requires an explicit versioned policy decision.

Ranks use full-precision floats and exact tie keys without epsilon-based score
clamping. Explanations may round a displayed score; full candidate records retain
actual values. Policy version and normalized weights are recorded; an experiment
hash combines these with the input scenario hash. Changing effective normalized
weights changes experiment identity while preserving scientific input identity.
Proportional raw weights, or differences lost to floating-point rounding, may
share that identity; the API and exports also preserve the raw request weights.

### Run reports and comparison safeguards

Each frozen PolicyRun contains one outcome and one decision trace per generated
job, complete per-site/overall energy/water/carbon/cost/latency totals, actual
completed counts after engine.finish(), and deadline-compliant/missed counts.
Deadline compliance rate is conditional on completed jobs (None if none);
deadline service rate divides compliant completions by **all generated jobs**,
so rejection losses cannot be hidden behind 100% conditional compliance.
Admitted jobs must finish within deadline; zero missed deadlines is a checked
consequence of hard admission rules, not a guarantee of full throughput.

Decision traces contain each site's feasibility reasons, available slots,
latency/completion prediction, feasible hypothetical resources, objective score
and (for multi-objective) normalized components. Predicted resources of unchosen
sites are hypothetical, never added to booked totals. The chosen-site explanation
states the rule and deterministic ties. Internal traces are complete at this
stage; Stage 04 must cap web previews/payloads and cannot expose this internal
report wholesale without its resource-budget work.

Each non-baseline run is compared separately against local_first. Strict parity
requires equality of exact completed-job ID sets, not counts. For nonparity,
`water_difference_l` and `headline_total_water_change_pct` are None, alongside
throughput counts and explicit warnings. Matched resources are sums for the
sorted exact intersection under each policy's actual assignment; matched changes
are labeled **shared completed jobs only** and are conditional subset statistics,
not unbiased full-service counterfactuals. Empty intersections have zero matched
resources but None matched change values. Both all-rejected sets are equal but
emit no-completed-work warnings and no percent headline.

With strict parity, difference = baseline - candidate, percentage = difference /
baseline * 100 when the baseline is positive. Negative and zero changes are
retained. Zero denominators or percentages outside finite numeric range produce
None with a specific warning, not infinity, a favorable zero, or clamped values.
The report retains the exact frozen Scenario (seed/name, job/site parameters,
assumptions and provenance) so results can be reproduced beyond an opaque hash.
Canonical report JSON includes units in field names, total-water values and
deadline/throughput rates; it serializes undefined values as null, never NaN/Inf.
All quantities are synthetic operational estimates, not measured water savings.

### Independent hand counterexamples verified by tests

1. For a 2 IT-kWh job, a nearby site with PUE 1.5, WUE .1 and GWI 2 yields
   `.2 + 6 = 6.2 L`; a farther site with WUE 1 and GWI .1 yields `2 + .3 = 2.3 L`.
   Locality chooses nearby; water-aware chooses farther, despite higher direct WUE.
2. Two capacity-one sites A/B have WUE 1/2 and zero grid water/PUE 1. A small
   1-kWh job near B arrives first and lasts ten minutes; a 100-kWh job near A
   arrives at minute one. Locality uses B then A: `2 + 100 = 102 L`. Greedy water
   uses A then B: `1 + 200 = 201 L`. Both jobs complete under both policies, so
   the valid difference is **-99 L**, approximately **-97.06%** under these invented
   inputs. This is a counterexample, not a production benchmark.
3. Restrict the second job above to A: locality completes two jobs, water-aware
   one. Lower aggregate liters cannot be reported as an equal-work improvement;
   only the shared first job has a conditional 2 vs 1 L comparison. Adding a
   third B-only job yields equal counts with different completed IDs, still no parity.
4. Three candidate normalized vectors are A=(0,.5,1/3,1), B=(1,0,1,0),
   C=(.5,1,0,1/3). Weights (1,2,3,4) normalize to (.1,.2,.3,.4): scores are
   .6, .4, and 23/60. The greedy compromise is C; it is not the water or carbon
   minimum. These are hand-derived checks, not a claim that this weighting is best.
