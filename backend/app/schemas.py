"""Explicit API v1 schemas. Scientific equations stay in app.simulation."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .limits import MAX_DECISIONS
from .simulation.models import MAX_SEED, SCENARIO_VERSION
from .simulation.policies import POLICY_VERSION, ObjectiveWeights, PolicyName

Preset = Literal["typical", "heatwave", "scarcity", "capacity"]
_DEFAULT_WEIGHTS = ObjectiveWeights()


class Schema(BaseModel):
    model_config = ConfigDict(
        extra="forbid", strict=True, allow_inf_nan=False, from_attributes=True
    )


class WeightRequest(Schema):
    water: float = Field(default=_DEFAULT_WEIGHTS.water, ge=0)
    carbon: float = Field(default=_DEFAULT_WEIGHTS.carbon, ge=0)
    cost: float = Field(default=_DEFAULT_WEIGHTS.cost, ge=0)
    latency: float = Field(default=_DEFAULT_WEIGHTS.latency, ge=0)

    @model_validator(mode="after")
    def positive_weight(self):
        ObjectiveWeights(**self.model_dump())
        return self


class CompareRequest(Schema):
    seed: int = Field(default=42, ge=0, le=MAX_SEED)
    job_count: int = Field(default=300, ge=50, le=2000)
    scenario: Preset = "typical"
    algorithms: list[PolicyName] = Field(
        default_factory=lambda: ["local_first", "water_aware"],
        min_length=2,
        max_length=3,
    )
    objective_weights: WeightRequest | None = None
    decision_limit: int = Field(default=10, ge=0, le=MAX_DECISIONS)

    @model_validator(mode="after")
    def comparison_contract(self):
        if len(set(self.algorithms)) != len(self.algorithms):
            raise ValueError("Algorithm choices must be unique")
        if not {"local_first", "water_aware"} <= set(self.algorithms):
            raise ValueError(
                "The comparison contract requires local_first and water_aware"
            )
        if (
            self.objective_weights is not None
            and "multi_objective" not in self.algorithms
        ):
            raise ValueError("objective_weights require multi_objective")
        return self


class HealthResponse(Schema):
    status: Literal["ok"] = "ok"
    service: Literal["aquacompute"] = "aquacompute"
    model_version: Literal["v1"] = "v1"
    stage: Literal["api"] = "api"
    simulation_available: Literal[True] = True


class Units(Schema):
    direct_water: Literal["L"] = "L"
    indirect_water: Literal["L"] = "L"
    total_water: Literal["L"] = "L"
    it_energy: Literal["kWh"] = "kWh"
    facility_energy: Literal["kWh"] = "kWh"
    carbon: Literal["kgCO2e"] = "kgCO2e"
    cost: Literal["USD"] = "USD"
    latency: Literal["ms"] = "ms"
    timeline: Literal["min"] = "min"
    multi_objective_score: Literal["dimensionless"] = "dimensionless"


class InputRanges(Schema):
    seed_min: int = 0
    seed_max: int = MAX_SEED
    job_count_min: int = 50
    job_count_max: int
    decision_limit_min: int = 0
    decision_limit_max: int = MAX_DECISIONS
    request_bytes_max: int
    response_bytes_max: int
    active_comparisons_max: Literal[1] = 1
    compute_seconds_max: float
    body_seconds_max: float


class ScenarioInfo(Schema):
    id: Preset
    label: str
    assumption: str


class AlgorithmInfo(Schema):
    id: PolicyName
    label: str
    required: bool
    objective: str


class MetadataResponse(Schema):
    model_version: Literal["v1"] = "v1"
    schema_version: Literal["1.0"] = "1.0"
    scenario_version: str = SCENARIO_VERSION
    policy_version: str = POLICY_VERSION
    synthetic: Literal[True] = True
    source_disclaimer: str
    scenarios: list[ScenarioInfo]
    algorithms: list[AlgorithmInfo]
    objective_order: tuple[str, ...]
    default_objective_weights: WeightRequest
    default_normalized_weights: tuple[float, float, float, float]
    limits: InputRanges
    defaults: CompareRequest
    units: Units = Field(default_factory=Units)
    model_boundary: tuple[str, ...]


class ResourcesResponse(Schema):
    it_energy_kwh: float = Field(ge=0)
    facility_energy_kwh: float = Field(ge=0)
    direct_water_l: float = Field(ge=0)
    indirect_water_l: float = Field(ge=0)
    total_water_l: float = Field(ge=0)
    carbon_kg_co2e: float = Field(ge=0)
    electricity_cost_usd: float = Field(ge=0)


class LocationResponse(Schema):
    latitude: float
    longitude: float


class FacilityResponse(Schema):
    id: str
    region_label: str
    location: LocationResponse
    capacity_slots: int
    pue: float
    wue_l_per_kwh_it: float
    grid_water_l_per_kwh_facility: float
    carbon_kg_per_kwh_facility: float
    usd_per_kwh_facility: float
    data_provenance: Literal["synthetic_illustrative"]


class JobResponse(Schema):
    id: str
    origin: LocationResponse
    arrival_min: float
    duration_min: float
    deadline_min: float
    energy_it_kwh: float
    slots_required: int
    max_network_latency_ms: float
    eligible_facility_ids: tuple[str, ...] | None
    data_provenance: Literal["synthetic_illustrative"]


class OutcomeResponse(Schema):
    job_id: str
    status: Literal["accepted", "rejected"]
    facility_id: str | None
    latency_ms: float | None
    completion_min: float | None
    resources: ResourcesResponse
    rejection_reason: str | None


class SummaryResponse(Schema):
    jobs_generated: int
    jobs_accepted: int
    jobs_rejected: int
    jobs_completed: int
    it_energy_served_kwh: float = Field(ge=0)
    acceptance_rate: float | None
    deadline_compliant_jobs: int
    deadline_missed_jobs: int
    deadline_compliance_rate: float | None
    deadline_service_rate: float | None
    resources: ResourcesResponse
    water_per_it_kwh: float | None
    mean_latency_ms: float | None
    p95_latency_ms: float | None
    max_latency_ms: float | None


class FacilityTotalsResponse(Schema):
    facility_id: str
    jobs_accepted: int
    resources: ResourcesResponse


class CandidateResponse(Schema):
    facility_id: str
    feasible: bool
    available_slots: int
    latency_ms: float
    completion_min: float
    failures: tuple[str, ...]
    predicted_resources: ResourcesResponse | None
    score: float | None
    normalized_objectives: tuple[float, ...] | None


class DecisionResponse(Schema):
    job_id: str
    chosen_facility_id: str | None
    explanation: str
    candidates: list[CandidateResponse]


class PolicyResponse(Schema):
    algorithm: PolicyName
    scenario_hash: str
    scenario_version: str
    policy_version: str
    normalized_weights: tuple[float, ...] | None
    summary: SummaryResponse
    by_facility: list[FacilityTotalsResponse]
    outcomes: list[OutcomeResponse]
    decisions: list[DecisionResponse]
    decisions_available: int
    decisions_returned: int
    decisions_truncated: bool


class MatchedTotalsResponse(Schema):
    baseline: ResourcesResponse
    candidate: ResourcesResponse


class ComparisonResponse(Schema):
    baseline_policy: PolicyName
    candidate_policy: PolicyName
    service_parity: bool
    baseline_jobs_completed: int
    candidate_jobs_completed: int
    shared_job_ids: tuple[str, ...]
    shared_job_count: int
    matched_job_totals: MatchedTotalsResponse
    water_difference_l: float | None
    headline_total_water_change_pct: float | None
    matched_water_difference_l: float | None
    matched_water_change_pct: float | None
    matched_basis: Literal["shared completed jobs only"]
    warnings: tuple[str, ...]


class AssumptionsResponse(Schema):
    data_provenance: Literal["synthetic_illustrative"]
    model_boundary: tuple[str, ...]


class ExportDescription(Schema):
    complete_job_inputs: Literal[True] = True
    complete_policy_outcomes: Literal[True] = True
    decision_preview: str = "First decision_limit jobs in deterministic arrival order; all outcomes retained"
    csv_strategy: str = "Join each policy outcome to jobs on job_id; one row per job and policy, include versions/units/provenance/parity"


class TimingResponse(Schema):
    elapsed_ms: float = Field(ge=0)


class CompareResponse(Schema):
    parameters: CompareRequest
    model_version: Literal["v1"] = "v1"
    schema_version: Literal["1.0"] = "1.0"
    scenario: Preset
    scenario_version: str
    policy_version: str
    scenario_hash: str
    experiment_hash: str
    seed: int
    job_count: int
    algorithms: tuple[PolicyName, ...]
    synthetic: Literal[True] = True
    source_disclaimer: str
    units: Units = Field(default_factory=Units)
    facilities: list[FacilityResponse]
    jobs: list[JobResponse]
    baseline: PolicyResponse
    water_aware: PolicyResponse
    multi_objective: PolicyResponse | None
    comparison: ComparisonResponse
    multi_objective_comparison: ComparisonResponse | None
    assumptions: AssumptionsResponse
    export: ExportDescription = Field(default_factory=ExportDescription)
    timing: TimingResponse


class FieldIssue(Schema):
    field: str
    message: str


class ErrorDetail(Schema):
    code: str
    message: str
    details: list[FieldIssue] | None = None


class ErrorEnvelope(Schema):
    error: ErrorDetail
