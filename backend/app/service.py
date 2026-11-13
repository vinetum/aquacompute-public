"""API projection/orchestration, delegating all scientific behavior to the library."""

import hashlib
import json
import time
from dataclasses import asdict

from .limits import ApiLimits, ComputeBudget, ResponseBudgetExceeded
from .schemas import (
    AlgorithmInfo,
    AssumptionsResponse,
    CandidateResponse,
    CompareRequest,
    CompareResponse,
    ComparisonResponse,
    DecisionResponse,
    FacilityResponse,
    FacilityTotalsResponse,
    InputRanges,
    JobResponse,
    MatchedTotalsResponse,
    MetadataResponse,
    OutcomeResponse,
    PolicyResponse,
    ResourcesResponse,
    ScenarioInfo,
    SummaryResponse,
    TimingResponse,
)
from .simulation.compare import compare_runs
from .simulation.fixtures import BASE_ASSUMPTIONS, PRESET_ASSUMPTIONS
from .simulation.generator import generate_scenario
from .simulation.policies import (
    OBJECTIVES,
    POLICIES,
    POLICY_VERSION,
    ObjectiveWeights,
    run_policy,
)

DISCLAIMER = "Synthetic scenario. Illustrative facility data and operating assumptions. Not measured water savings; online greedy heuristics have no global optimality guarantee."


def resources(value):
    return ResourcesResponse.model_validate(value)


def metadata(limits: ApiLimits) -> MetadataResponse:
    labels = {
        "typical": "Typical",
        "heatwave": "Heatwave",
        "scarcity": "Scarcity",
        "capacity": "Capacity constrained",
    }
    objectives = {
        "local_first": "Minimum feasible synthetic network latency",
        "water_aware": "Minimum feasible direct plus indirect modeled water",
        "multi_objective": "Weighted per-arrival normalized water/carbon/cost/latency; dimensionless and subjective",
    }
    return MetadataResponse(
        default_objective_weights=asdict(ObjectiveWeights()),
        default_normalized_weights=ObjectiveWeights().normalized,
        source_disclaimer=DISCLAIMER,
        scenarios=[
            ScenarioInfo(id=name, label=labels[name], assumption=assumption)
            for name, assumption in PRESET_ASSUMPTIONS.items()
        ],
        algorithms=[
            AlgorithmInfo(
                id=name,
                label=name.replace("_", " ").title(),
                required=name != "multi_objective",
                objective=objectives[name],
            )
            for name in POLICIES
        ],
        objective_order=OBJECTIVES,
        limits=InputRanges(
            job_count_max=limits.max_jobs,
            request_bytes_max=limits.request_bytes,
            response_bytes_max=limits.response_bytes,
            compute_seconds_max=float(limits.compute_seconds),
            body_seconds_max=float(limits.body_seconds),
        ),
        defaults=CompareRequest(job_count=min(300, limits.max_jobs)),
        model_boundary=BASE_ASSUMPTIONS,
    )


def project_run(run, decision_limit: int) -> PolicyResponse:
    totals = run.totals
    summary = SummaryResponse(
        it_energy_served_kwh=totals.resources.it_energy_kwh,
        jobs_generated=totals.jobs_generated,
        jobs_accepted=totals.jobs_accepted,
        jobs_rejected=totals.jobs_rejected,
        jobs_completed=run.jobs_completed,
        acceptance_rate=totals.acceptance_rate,
        deadline_compliant_jobs=run.deadline_compliant_jobs,
        deadline_missed_jobs=run.deadline_missed_jobs,
        deadline_compliance_rate=run.deadline_compliance_rate,
        deadline_service_rate=run.deadline_service_rate,
        resources=resources(totals.resources),
        water_per_it_kwh=totals.water_per_it_kwh,
        mean_latency_ms=totals.mean_latency_ms,
        p95_latency_ms=totals.p95_latency_ms,
        max_latency_ms=totals.max_latency_ms,
    )
    outcomes = [
        OutcomeResponse(
            job_id=row.job.id,
            status=row.status,
            facility_id=row.facility_id,
            latency_ms=row.latency_ms,
            completion_min=row.completion_min,
            resources=resources(row.resources),
            rejection_reason=row.rejection_reason,
        )
        for row in run.outcomes
    ]
    decisions = [
        DecisionResponse(
            job_id=d.job_id,
            chosen_facility_id=d.chosen_facility_id,
            explanation=d.explanation,
            candidates=[
                CandidateResponse(
                    **asdict(row.candidate),
                    feasible=row.candidate.feasible,
                    predicted_resources=resources(row.predicted_resources)
                    if row.predicted_resources is not None
                    else None,
                    score=row.score,
                    normalized_objectives=row.normalized_objectives,
                )
                for row in d.candidates
            ],
        )
        for d in run.decisions[:decision_limit]
    ]
    return PolicyResponse(
        algorithm=run.policy,
        scenario_hash=run.scenario_hash,
        scenario_version=run.scenario_version,
        policy_version=run.policy_version,
        normalized_weights=run.normalized_weights,
        summary=summary,
        by_facility=[
            FacilityTotalsResponse(
                facility_id=row.facility_id,
                jobs_accepted=row.jobs_accepted,
                resources=resources(row.resources),
            )
            for row in totals.by_facility
        ],
        outcomes=outcomes,
        decisions=decisions,
        decisions_available=len(run.decisions),
        decisions_returned=len(decisions),
        decisions_truncated=len(decisions) < len(run.decisions),
    )


def project_comparison(pair) -> ComparisonResponse:
    values = {
        name: getattr(pair, name)
        for name in ComparisonResponse.model_fields
        if name != "matched_job_totals"
    }
    return ComparisonResponse(
        **values,
        matched_job_totals=MatchedTotalsResponse(
            baseline=resources(pair.matched_baseline_resources),
            candidate=resources(pair.matched_candidate_resources),
        ),
    )


def execute_comparison(request: CompareRequest, limits: ApiLimits) -> bytes:
    started = time.perf_counter()
    budget = ComputeBudget(limits.compute_seconds)
    budget.check()
    snapshot = generate_scenario(request.seed, request.job_count, request.scenario)
    if (
        len(snapshot.jobs) != request.job_count
        or snapshot.seed != request.seed
        or snapshot.name != request.scenario
    ):
        raise ValueError("Scenario generator returned inconsistent inputs")
    budget.check()
    algorithms = tuple(name for name in POLICIES if name in request.algorithms)
    weights = (
        ObjectiveWeights(**request.objective_weights.model_dump())
        if request.objective_weights
        else ObjectiveWeights()
    )
    runs = {}
    for name in algorithms:
        runs[name] = run_policy(
            snapshot,
            name,
            weights if name == "multi_objective" else None,
            checkpoint=budget.check,
        )
        budget.check()
    pairs = {
        name: compare_runs(snapshot, runs["local_first"], runs[name])
        for name in algorithms
        if name != "local_first"
    }
    budget.check()
    config = {
        "scenario_hash": snapshot.scenario_hash,
        "policy_version": POLICY_VERSION,
        "policies": algorithms,
        "normalized_weights": weights.normalized
        if "multi_objective" in algorithms
        else None,
    }
    identity = hashlib.sha256(
        json.dumps(
            config, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode()
    ).hexdigest()
    projected = {
        name: project_run(run, request.decision_limit) for name, run in runs.items()
    }
    response = CompareResponse(
        parameters=request.model_copy(update={"algorithms": list(algorithms)}),
        scenario=request.scenario,
        scenario_version=snapshot.scenario_version,
        policy_version=POLICY_VERSION,
        scenario_hash=snapshot.scenario_hash,
        experiment_hash=identity,
        seed=snapshot.seed,
        job_count=len(snapshot.jobs),
        algorithms=algorithms,
        source_disclaimer=DISCLAIMER,
        facilities=[
            FacilityResponse.model_validate(row) for row in snapshot.facilities
        ],
        jobs=[JobResponse.model_validate(row) for row in snapshot.jobs],
        baseline=projected["local_first"],
        water_aware=projected["water_aware"],
        multi_objective=projected.get("multi_objective"),
        comparison=project_comparison(pairs["water_aware"]),
        multi_objective_comparison=project_comparison(pairs["multi_objective"])
        if "multi_objective" in pairs
        else None,
        assumptions=AssumptionsResponse(
            data_provenance=snapshot.data_provenance,
            model_boundary=snapshot.assumptions,
        ),
        timing=TimingResponse(elapsed_ms=(time.perf_counter() - started) * 1000),
    )
    budget.check()
    encoded = response.model_dump_json().encode()
    budget.check()
    if len(encoded) > limits.response_bytes:
        raise ResponseBudgetExceeded()
    return encoded
