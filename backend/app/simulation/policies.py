"""Deterministic online greedy policies. No policy sees future arrivals."""

import math
from collections.abc import Callable
from dataclasses import dataclass
from typing import Literal

from .accounting import RunTotals, aggregate_outcomes, estimate_resources
from .engine import CapacityEngine
from .models import Candidate, JobOutcome, ResourceUsage, Scenario, real

PolicyName = Literal["local_first", "water_aware", "multi_objective"]
POLICIES: tuple[PolicyName, ...] = ("local_first", "water_aware", "multi_objective")
POLICY_VERSION = "online-greedy-v1"
OBJECTIVES = ("water", "carbon", "cost", "latency")


@dataclass(frozen=True, slots=True)
class ObjectiveWeights:
    water: float = 1
    carbon: float = 1
    cost: float = 1
    latency: float = 1

    def __post_init__(self):
        for name in OBJECTIVES:
            object.__setattr__(self, name, real(getattr(self, name), name))
        if not any(getattr(self, name) > 0 for name in OBJECTIVES):
            raise ValueError("At least one objective weight must be positive")

    @property
    def normalized(self) -> tuple[float, ...]:
        # Rescale first: even finite weights near float max must not overflow.
        maximum = max(getattr(self, name) for name in OBJECTIVES)
        scaled = tuple(getattr(self, name) / maximum for name in OBJECTIVES)
        denominator = math.fsum(scaled)
        return tuple(value / denominator for value in scaled)


@dataclass(frozen=True, slots=True)
class CandidateScore:
    candidate: Candidate
    predicted_resources: ResourceUsage | None
    score: float | None
    normalized_objectives: tuple[float, ...] | None = None


@dataclass(frozen=True, slots=True)
class Decision:
    job_id: str
    chosen_facility_id: str | None
    candidates: tuple[CandidateScore, ...]
    explanation: str


@dataclass(frozen=True, slots=True)
class PolicyRun:
    policy: PolicyName
    scenario_hash: str
    scenario_version: str
    policy_version: str
    normalized_weights: tuple[float, ...] | None
    outcomes: tuple[JobOutcome, ...]
    totals: RunTotals
    jobs_completed: int
    deadline_compliant_jobs: int
    deadline_missed_jobs: int
    decisions: tuple[Decision, ...]

    @property
    def deadline_compliance_rate(self) -> float | None:
        return (
            self.deadline_compliant_jobs / self.jobs_completed
            if self.jobs_completed
            else None
        )

    @property
    def deadline_service_rate(self) -> float | None:
        """Fraction of generated jobs served by deadline, including rejection losses."""
        return (
            self.deadline_compliant_jobs / self.totals.jobs_generated
            if self.totals.jobs_generated
            else None
        )


def _objectives(row: CandidateScore) -> tuple[float, ...]:
    resources = row.predicted_resources
    if resources is None:
        raise ValueError("Only feasible candidates can be scored")
    return (
        resources.total_water_l,
        resources.carbon_kg_co2e,
        resources.electricity_cost_usd,
        row.candidate.latency_ms,
    )


def run_policy(
    scenario: Scenario,
    policy: PolicyName,
    weights: ObjectiveWeights | None = None,
    *,
    checkpoint: Callable[[], None] | None = None,
) -> PolicyRun:
    if policy not in POLICIES:
        raise ValueError("Unknown scheduling policy")
    if weights is not None and not isinstance(weights, ObjectiveWeights):
        raise ValueError("weights must be immutable ObjectiveWeights")
    if weights is not None and policy != "multi_objective":
        raise ValueError("Weights apply only to multi_objective")
    normalized_weights = (
        (weights or ObjectiveWeights()).normalized
        if policy == "multi_objective"
        else None
    )
    engine = CapacityEngine(scenario)
    sites = {site.id: site for site in scenario.facilities}
    decisions = []
    while (job := engine.next_job) is not None:
        if checkpoint is not None:
            checkpoint()
        candidates = engine.evaluate_next()
        predictions = tuple(
            CandidateScore(
                c,
                estimate_resources(job, sites[c.facility_id]) if c.feasible else None,
                None,
            )
            for c in candidates
        )
        feasible = tuple(row for row in predictions if row.candidate.feasible)
        bounds = ()
        if policy == "multi_objective" and feasible:
            values = tuple(_objectives(row) for row in feasible)
            bounds = tuple((min(column), max(column)) for column in zip(*values))
        scored = []
        for row in predictions:
            score, components = None, None
            if row.candidate.feasible:
                raw = _objectives(row)
                if policy == "local_first":
                    score = raw[3]
                elif policy == "water_aware":
                    score = raw[0]
                else:
                    components = tuple(
                        (value - low) / (high - low) if high > low else 0.0
                        for value, (low, high) in zip(raw, bounds)
                    )
                    score = math.fsum(
                        w * x for w, x in zip(normalized_weights, components)
                    )
                real(score, "policy score")
            scored.append(
                CandidateScore(
                    row.candidate, row.predicted_resources, score, components
                )
            )
        available = tuple(row for row in scored if row.score is not None)
        # Both water and multi-objective ties prefer latency then site ID;
        # local-first's duplicated latency key is harmless and explicit.
        winner = (
            min(
                available,
                key=lambda row: (
                    row.score,
                    row.candidate.latency_ms,
                    row.candidate.facility_id,
                ),
            )
            if available
            else None
        )
        chosen = winner.candidate.facility_id if winner else None
        engine.decide(chosen)
        if winner:
            unit = {
                "local_first": "ms",
                "water_aware": "modeled L",
                "multi_objective": "dimensionless weighted score",
            }[policy]
            explanation = f"{policy}: minimum feasible score {winner.score:.12g} {unit} at {chosen}; ties ordered by latency then facility ID. Online greedy, not globally optimal."
        else:
            explanation = "No feasible facility; rejected without queue or resource consumption. Candidate failures are recorded."
        decisions.append(Decision(job.id, chosen, tuple(scored), explanation))
    if checkpoint is not None:
        checkpoint()
    outcomes = engine.finish()
    completed = sum(engine.job_status(row.job.id) == "completed" for row in outcomes)
    compliant = sum(
        row.status == "accepted" and row.completion_min <= row.job.deadline_min
        for row in outcomes
    )
    totals = aggregate_outcomes(outcomes, scenario)
    if checkpoint is not None:
        checkpoint()
    if completed != totals.jobs_accepted or compliant != completed:
        raise ValueError(
            "A finished policy run must complete every admitted job within its deadline"
        )
    return PolicyRun(
        policy,
        scenario.scenario_hash,
        scenario.scenario_version,
        POLICY_VERSION,
        normalized_weights,
        outcomes,
        totals,
        completed,
        compliant,
        completed - compliant,
        tuple(decisions),
    )
