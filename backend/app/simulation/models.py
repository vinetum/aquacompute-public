"""Immutable inputs and outcomes with explicit units and strict validation."""

import hashlib
import json
import math
from dataclasses import asdict, dataclass, field
from typing import Literal

PROVENANCE = "synthetic_illustrative"
SCENARIO_VERSION = "synthetic-v1"
MAX_SEED = 2**32 - 1
SCENARIOS = ("typical", "heatwave", "scarcity", "capacity")


def real(
    value: object, name: str, minimum: float = 0, *, positive: bool = False
) -> float:
    if type(value) not in (int, float):
        raise ValueError(f"{name} must be a finite number, not a boolean or string")
    try:
        result = float(value)
    except OverflowError as exc:
        raise ValueError(f"{name} is outside finite numeric range") from exc
    if (
        not math.isfinite(result)
        or result < minimum
        or (positive and result <= minimum)
    ):
        raise ValueError(
            f"{name} must be finite and {'>' if positive else '>='} {minimum}"
        )
    return result


def integer(value: object, name: str, minimum: int, maximum: int | None = None) -> int:
    if (
        type(value) is not int
        or value < minimum
        or (maximum is not None and value > maximum)
    ):
        raise ValueError(f"{name} must be an integer in its allowed range")
    return value


def text(value: object, name: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a nonempty string")


@dataclass(frozen=True, slots=True)
class Location:
    latitude: float
    longitude: float

    def __post_init__(self):
        lat = real(self.latitude, "latitude", -90)
        lon = real(self.longitude, "longitude", -180)
        if lat > 90 or lon > 180:
            raise ValueError("Coordinates out of range")
        object.__setattr__(self, "latitude", lat)
        object.__setattr__(self, "longitude", lon)


@dataclass(frozen=True, slots=True)
class Facility:
    id: str
    region_label: str
    location: Location
    capacity_slots: int
    pue: float
    wue_l_per_kwh_it: float
    grid_water_l_per_kwh_facility: float
    carbon_kg_per_kwh_facility: float
    usd_per_kwh_facility: float
    data_provenance: Literal["synthetic_illustrative"] = PROVENANCE

    def __post_init__(self):
        text(self.id, "facility id")
        text(self.region_label, "region label")
        if not isinstance(self.location, Location):
            raise ValueError("location must be an immutable Location")
        integer(self.capacity_slots, "capacity_slots", 1)
        for name in (
            "pue",
            "wue_l_per_kwh_it",
            "grid_water_l_per_kwh_facility",
            "carbon_kg_per_kwh_facility",
            "usd_per_kwh_facility",
        ):
            object.__setattr__(
                self, name, real(getattr(self, name), name, 1 if name == "pue" else 0)
            )
        if self.data_provenance != PROVENANCE:
            raise ValueError("Facilities must explicitly have synthetic provenance")


@dataclass(frozen=True, slots=True)
class Job:
    id: str
    origin: Location
    arrival_min: float
    duration_min: float
    deadline_min: float
    energy_it_kwh: float
    slots_required: int
    max_network_latency_ms: float
    eligible_facility_ids: tuple[str, ...] | None = None
    data_provenance: Literal["synthetic_illustrative"] = PROVENANCE

    def __post_init__(self):
        text(self.id, "job id")
        if not isinstance(self.origin, Location):
            raise ValueError("origin must be an immutable Location")
        for name in (
            "arrival_min",
            "duration_min",
            "deadline_min",
            "energy_it_kwh",
            "max_network_latency_ms",
        ):
            object.__setattr__(
                self,
                name,
                real(
                    getattr(self, name),
                    name,
                    positive=name in {"duration_min", "energy_it_kwh"},
                ),
            )
        integer(self.slots_required, "slots_required", 1)
        if self.data_provenance != PROVENANCE:
            raise ValueError("Jobs must explicitly have synthetic provenance")
        if self.deadline_min <= self.arrival_min:
            raise ValueError("deadline must be after arrival")
        finish = self.arrival_min + self.duration_min
        if not math.isfinite(finish) or finish <= self.arrival_min:
            raise ValueError(
                "Job runtime must produce a finite, representable positive timeline"
            )
        eligible = self.eligible_facility_ids
        if eligible is not None:
            if type(eligible) is not tuple or any(
                not isinstance(x, str) or not x.strip() for x in eligible
            ):
                raise ValueError(
                    "eligible_facility_ids must be an immutable tuple of IDs or None"
                )
            if len(set(eligible)) != len(eligible):
                raise ValueError("Duplicate eligible facility ID")
            object.__setattr__(self, "eligible_facility_ids", tuple(sorted(eligible)))


@dataclass(frozen=True, slots=True)
class Scenario:
    name: str
    seed: int
    facilities: tuple[Facility, ...]
    jobs: tuple[Job, ...]
    assumptions: tuple[str, ...] = ()
    scenario_version: str = SCENARIO_VERSION
    data_provenance: Literal["synthetic_illustrative"] = PROVENANCE

    def __post_init__(self):
        text(self.name, "scenario name")
        text(self.scenario_version, "scenario_version")
        integer(self.seed, "seed", 0, MAX_SEED)
        for name, kind in (("facilities", Facility), ("jobs", Job)):
            values = getattr(self, name)
            if type(values) is not tuple or any(
                not isinstance(x, kind) for x in values
            ):
                raise ValueError(
                    f"{name} must be an immutable tuple of {kind.__name__}"
                )
            if len({x.id for x in values}) != len(values):
                raise ValueError(f"Duplicate ID in {name}")
        if not self.facilities:
            raise ValueError("At least one facility required")
        if type(self.assumptions) is not tuple or any(
            not isinstance(x, str) for x in self.assumptions
        ):
            raise ValueError("assumptions must be an immutable tuple of strings")
        if self.data_provenance != PROVENANCE:
            raise ValueError("Scenario must have synthetic provenance")
        ids = {site.id for site in self.facilities}
        for job in self.jobs:
            if (
                job.eligible_facility_ids is not None
                and not set(job.eligible_facility_ids) <= ids
            ):
                raise ValueError("Job eligibility references an unknown facility")
        object.__setattr__(
            self, "facilities", tuple(sorted(self.facilities, key=lambda x: x.id))
        )
        object.__setattr__(
            self, "jobs", tuple(sorted(self.jobs, key=lambda x: (x.arrival_min, x.id)))
        )

    def canonical_json(self) -> str:
        return json.dumps(
            asdict(self), sort_keys=True, separators=(",", ":"), allow_nan=False
        )

    @property
    def scenario_hash(self) -> str:
        return hashlib.sha256(self.canonical_json().encode()).hexdigest()


@dataclass(frozen=True, slots=True)
class ResourceUsage:
    it_energy_kwh: float = 0
    facility_energy_kwh: float = 0
    direct_water_l: float = 0
    indirect_water_l: float = 0
    carbon_kg_co2e: float = 0
    electricity_cost_usd: float = 0

    def __post_init__(self):
        for name in self.__dataclass_fields__:
            object.__setattr__(self, name, real(getattr(self, name), name))
        real(self.total_water_l, "total_water_l")
        if self.it_energy_kwh:
            real(self.total_water_l / self.it_energy_kwh, "water_per_it_kwh")
        if self.facility_energy_kwh < self.it_energy_kwh:
            raise ValueError("Facility energy cannot be less than IT energy")

    @property
    def total_water_l(self) -> float:
        return self.direct_water_l + self.indirect_water_l


@dataclass(frozen=True, slots=True)
class Candidate:
    facility_id: str
    available_slots: int
    latency_ms: float
    completion_min: float
    failures: tuple[str, ...]

    @property
    def feasible(self) -> bool:
        return not self.failures


@dataclass(frozen=True, slots=True)
class JobOutcome:
    job: Job
    status: Literal["accepted", "rejected"]
    facility_id: str | None = None
    latency_ms: float | None = None
    completion_min: float | None = None
    resources: ResourceUsage = field(default_factory=ResourceUsage)
    rejection_reason: str | None = None

    def __post_init__(self):
        if not isinstance(self.job, Job) or not isinstance(
            self.resources, ResourceUsage
        ):
            raise ValueError("Outcome must contain typed immutable job/resources")
        if self.status == "rejected":
            if any(
                x is not None
                for x in (self.facility_id, self.latency_ms, self.completion_min)
            ):
                raise ValueError(
                    "Rejected jobs cannot have an assignment or completion"
                )
            if (
                self.resources != ResourceUsage()
                or self.rejection_reason != "no_feasible_facility"
            ):
                raise ValueError(
                    "Rejected jobs have zero consumption and an explicit rejection reason"
                )
        elif self.status == "accepted":
            text(self.facility_id, "assigned facility ID")
            latency = real(self.latency_ms, "latency_ms")
            completion = real(self.completion_min, "completion_min")
            expected = self.job.arrival_min + self.job.duration_min + latency / 60000
            if (
                completion != expected
                or completion > self.job.deadline_min
                or latency > self.job.max_network_latency_ms
            ):
                raise ValueError(
                    "Accepted outcome breaks job timeline or latency constraints"
                )
            if (
                self.resources.it_energy_kwh != self.job.energy_it_kwh
                or self.rejection_reason is not None
            ):
                raise ValueError(
                    "Accepted outcome must book exactly the job's IT energy"
                )
            if (
                self.job.eligible_facility_ids is not None
                and self.facility_id not in self.job.eligible_facility_ids
            ):
                raise ValueError("Accepted outcome is ineligible for its facility")
        else:
            raise ValueError("Invalid outcome status")
