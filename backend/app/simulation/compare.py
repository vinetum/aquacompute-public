"""Workload-controlled comparisons, with explicit service-parity safeguards."""

import hashlib
import json
import math
from dataclasses import dataclass, fields, is_dataclass

from .accounting import RunTotals, aggregate_outcomes, sum_resources
from .generator import generate_scenario
from .models import ResourceUsage, Scenario
from .policies import POLICIES, POLICY_VERSION, ObjectiveWeights, PolicyRun, run_policy


@dataclass(frozen=True, slots=True)
class PairComparison:
    baseline_policy: str
    candidate_policy: str
    service_parity: bool
    baseline_jobs_completed: int
    candidate_jobs_completed: int
    shared_job_ids: tuple[str, ...]
    shared_job_count: int
    matched_baseline_resources: ResourceUsage
    matched_candidate_resources: ResourceUsage
    water_difference_l: float | None
    headline_total_water_change_pct: float | None
    matched_water_difference_l: float | None
    matched_water_change_pct: float | None
    matched_basis: str
    warnings: tuple[str, ...]


def _percent(baseline: float, candidate: float) -> float | None:
    if baseline == 0:
        return None
    value = (baseline - candidate) / baseline * 100
    return value if math.isfinite(value) else None


def compare_runs(
    scenario: Scenario, baseline: PolicyRun, candidate: PolicyRun
) -> PairComparison:
    for run in (baseline, candidate):
        if (
            run.scenario_hash != scenario.scenario_hash
            or run.scenario_version != scenario.scenario_version
        ):
            raise ValueError("Cannot compare runs from different scientific inputs")
        verified = aggregate_outcomes(run.outcomes, scenario)
        if run.totals != verified or run.jobs_completed != verified.jobs_accepted:
            raise ValueError("Run totals or completion counts are inconsistent")
        compliant = sum(
            row.status == "accepted" and row.completion_min <= row.job.deadline_min
            for row in run.outcomes
        )
        if (
            run.deadline_compliant_jobs != compliant
            or run.deadline_missed_jobs != run.jobs_completed - compliant
        ):
            raise ValueError("Run deadline counts are inconsistent")
    left = {row.job.id: row for row in baseline.outcomes if row.status == "accepted"}
    right = {row.job.id: row for row in candidate.outcomes if row.status == "accepted"}
    shared = tuple(sorted(left.keys() & right.keys()))
    parity = left.keys() == right.keys()
    matched_left = sum_resources(tuple(left[job_id].resources for job_id in shared))
    matched_right = sum_resources(tuple(right[job_id].resources for job_id in shared))
    left_water, right_water = (
        baseline.totals.resources.total_water_l,
        candidate.totals.resources.total_water_l,
    )
    headline = _percent(left_water, right_water) if parity else None
    matched_pct = (
        _percent(matched_left.total_water_l, matched_right.total_water_l)
        if shared
        else None
    )
    warnings = []
    if not parity:
        warnings.extend(
            (
                "different_completed_jobs_compare_with_care",
                "matched_subset_is_not_an_unbiased_full_service_counterfactual",
            )
        )
    if not shared:
        warnings.append("no_shared_completed_jobs")
    if not left and not right:
        warnings.append("no_completed_jobs")
    if parity and left_water == 0:
        warnings.append("baseline_water_zero_percentage_undefined")
    elif parity and headline is None:
        warnings.append("headline_percentage_outside_finite_range")
    if shared and matched_left.total_water_l == 0:
        warnings.append("matched_baseline_water_zero_percentage_undefined")
    elif shared and matched_pct is None:
        warnings.append("matched_percentage_outside_finite_range")
    return PairComparison(
        baseline.policy,
        candidate.policy,
        parity,
        baseline.jobs_completed,
        candidate.jobs_completed,
        shared,
        len(shared),
        matched_left,
        matched_right,
        left_water - right_water if parity else None,
        headline,
        matched_left.total_water_l - matched_right.total_water_l if shared else None,
        matched_pct,
        "shared completed jobs only",
        tuple(warnings),
    )


def _json_value(value):
    if is_dataclass(value):
        result = {f.name: _json_value(getattr(value, f.name)) for f in fields(value)}
        if isinstance(value, ResourceUsage):
            result["total_water_l"] = value.total_water_l
        if isinstance(value, RunTotals):
            result.update(
                acceptance_rate=value.acceptance_rate,
                water_per_it_kwh=value.water_per_it_kwh,
            )
        if isinstance(value, PolicyRun):
            result["deadline_compliance_rate"] = value.deadline_compliance_rate
            result["deadline_service_rate"] = value.deadline_service_rate
        return result
    if isinstance(value, tuple):
        return [_json_value(item) for item in value]
    return value


@dataclass(frozen=True, slots=True)
class ComparisonReport:
    scenario_hash: str
    experiment_hash: str
    policy_version: str
    scenario: Scenario
    runs: tuple[PolicyRun, ...]
    comparisons: tuple[PairComparison, ...]
    disclaimer: str = "Synthetic illustrative assumptions, not measured water savings. Online greedy heuristics; no global optimality guarantee."

    def canonical_json(self) -> str:
        return json.dumps(
            _json_value(self), sort_keys=True, separators=(",", ":"), allow_nan=False
        )


def compare_scenario(
    scenario: Scenario, weights: ObjectiveWeights | None = None
) -> ComparisonReport:
    if weights is not None and not isinstance(weights, ObjectiveWeights):
        raise ValueError("weights must be immutable ObjectiveWeights")
    chosen_weights = weights or ObjectiveWeights()
    identity = scenario.scenario_hash
    runs = tuple(
        run_policy(
            scenario, policy, chosen_weights if policy == "multi_objective" else None
        )
        for policy in POLICIES
    )
    if (
        any(run.scenario_hash != identity for run in runs)
        or scenario.scenario_hash != identity
    ):
        raise ValueError("Scientific inputs changed during comparison")
    parameters = {
        "scenario_hash": identity,
        "policy_version": POLICY_VERSION,
        "policies": POLICIES,
        "normalized_weights": chosen_weights.normalized,
    }
    experiment_hash = hashlib.sha256(
        json.dumps(
            parameters, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode()
    ).hexdigest()
    return ComparisonReport(
        identity,
        experiment_hash,
        POLICY_VERSION,
        scenario,
        runs,
        tuple(compare_runs(scenario, runs[0], run) for run in runs[1:]),
    )


def run_comparison(
    seed: int = 42,
    job_count: int = 300,
    scenario: str = "typical",
    weights: ObjectiveWeights | None = None,
) -> ComparisonReport:
    snapshot = generate_scenario(seed, job_count, scenario)
    return compare_scenario(snapshot, weights)
