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

For each arriving job, evaluate **the same feasible candidates** and choose the site with lowest modeled network latency; tie-break by `facility_id`. It is not random and does not consider water in the objective.

### `water_aware` optimization

For the exact same feasible candidate set, minimize **predicted total operational water for that specific job**:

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
