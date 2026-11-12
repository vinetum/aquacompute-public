"""Pure accounting of synthetic operational consumption; no optimization claims."""

import math
from dataclasses import dataclass, fields

from .models import Facility, Job, JobOutcome, ResourceUsage, Scenario


def estimate_resources(job: Job, site: Facility) -> ResourceUsage:
    """Full-run estimates for accepted work, excluding idle/network/embodied use."""
    energy = job.energy_it_kwh * site.pue
    return ResourceUsage(
        it_energy_kwh=job.energy_it_kwh,
        facility_energy_kwh=energy,
        direct_water_l=job.energy_it_kwh * site.wue_l_per_kwh_it,
        indirect_water_l=energy * site.grid_water_l_per_kwh_facility,
        carbon_kg_co2e=energy * site.carbon_kg_per_kwh_facility,
        electricity_cost_usd=energy * site.usd_per_kwh_facility,
    )


def sum_resources(values: tuple[ResourceUsage, ...]) -> ResourceUsage:
    try:
        return ResourceUsage(
            **{
                f.name: math.fsum(getattr(x, f.name) for x in values)
                for f in fields(ResourceUsage)
            }
        )
    except OverflowError as exc:
        raise ValueError("Aggregate outside finite numeric range") from exc


@dataclass(frozen=True, slots=True)
class FacilityTotals:
    facility_id: str
    jobs_accepted: int
    resources: ResourceUsage


@dataclass(frozen=True, slots=True)
class RunTotals:
    jobs_generated: int
    jobs_accepted: int
    jobs_rejected: int
    resources: ResourceUsage
    by_facility: tuple[FacilityTotals, ...]
    mean_latency_ms: float | None
    p95_latency_ms: float | None
    max_latency_ms: float | None

    @property
    def acceptance_rate(self) -> float | None:
        return self.jobs_accepted / self.jobs_generated if self.jobs_generated else None

    @property
    def water_per_it_kwh(self) -> float | None:
        return (
            self.resources.total_water_l / self.resources.it_energy_kwh
            if self.resources.it_energy_kwh
            else None
        )


def aggregate_outcomes(
    outcomes: tuple[JobOutcome, ...], scenario: Scenario
) -> RunTotals:
    if len({x.job.id for x in outcomes}) != len(outcomes):
        raise ValueError("Duplicate job outcome would double count resources")
    expected_jobs = {j.id: j for j in scenario.jobs}
    if {x.job.id for x in outcomes} != expected_jobs.keys():
        raise ValueError(
            "A complete set of outcomes for the declared workload is required"
        )
    if any(row.job != expected_jobs[row.job.id] for row in outcomes):
        raise ValueError("Outcome job inputs differ from the immutable workload")
    facilities = scenario.facilities
    sites = {s.id: s for s in facilities}
    if len(sites) != len(facilities):
        raise ValueError("Duplicate facility ID")
    accepted = tuple(x for x in outcomes if x.status == "accepted")
    groups: dict[str, list[ResourceUsage]] = {s.id: [] for s in facilities}
    for outcome in accepted:
        if outcome.facility_id not in sites:
            raise ValueError("Outcome references unknown facility")
        if outcome.resources != estimate_resources(
            outcome.job, sites[outcome.facility_id]
        ):
            raise ValueError(
                "Outcome resources do not match job and facility assumptions"
            )
        groups[outcome.facility_id].append(outcome.resources)
    by_site = tuple(
        FacilityTotals(s, len(groups[s]), sum_resources(tuple(groups[s])))
        for s in sorted(sites)
    )
    latencies = sorted(x.latency_ms for x in accepted)
    return RunTotals(
        jobs_generated=len(outcomes),
        jobs_accepted=len(accepted),
        jobs_rejected=len(outcomes) - len(accepted),
        resources=sum_resources(tuple(x.resources for x in outcomes)),
        by_facility=by_site,
        mean_latency_ms=math.fsum(x / len(latencies) for x in latencies)
        if latencies
        else None,
        p95_latency_ms=latencies[math.ceil(0.95 * len(latencies)) - 1]
        if latencies
        else None,
        max_latency_ms=latencies[-1] if latencies else None,
    )
