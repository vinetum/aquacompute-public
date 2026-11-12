import math
from dataclasses import FrozenInstanceError, replace

import pytest
from app.simulation.models import JobOutcome, Location, ResourceUsage, Scenario


@pytest.mark.parametrize(
    "field",
    [
        "pue",
        "wue_l_per_kwh_it",
        "grid_water_l_per_kwh_facility",
        "carbon_kg_per_kwh_facility",
        "usd_per_kwh_facility",
    ],
)
@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf, True, "1"])
def test_site_rejects_nonfinite_and_coerced_quantities(site, field, value):
    with pytest.raises(ValueError):
        replace(site, **{field: value})


@pytest.mark.parametrize(
    "field",
    [
        "arrival_min",
        "duration_min",
        "deadline_min",
        "energy_it_kwh",
        "max_network_latency_ms",
    ],
)
@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf, True, "1"])
def test_job_rejects_nonfinite_and_coerced_quantities(job, field, value):
    with pytest.raises(ValueError):
        replace(job, **{field: value})


@pytest.mark.parametrize(
    "changes",
    [
        {"pue": 0.99},
        {"capacity_slots": 0},
        {"capacity_slots": 1.0},
        {"capacity_slots": True},
        {"id": " "},
        {"data_provenance": "measured"},
        {"wue_l_per_kwh_it": -1},
    ],
)
def test_invalid_site_domains(site, changes):
    with pytest.raises(ValueError):
        replace(site, **changes)


@pytest.mark.parametrize(
    "changes",
    [
        {"duration_min": 0},
        {"energy_it_kwh": 0},
        {"arrival_min": -1},
        {"deadline_min": 0},
        {"slots_required": True},
        {"slots_required": 1.0},
        {"slots_required": 0},
        {"eligible_facility_ids": ["site"]},
        {"eligible_facility_ids": ("site", "site")},
        {"data_provenance": "real"},
    ],
)
def test_invalid_job_domains(job, changes):
    with pytest.raises(ValueError):
        replace(job, **changes)


@pytest.mark.parametrize(
    "coordinates",
    [(91, 0), (-91, 0), (0, 181), (0, -181), (math.nan, 0), (0, math.inf), (True, 0)],
)
def test_invalid_geography(coordinates):
    with pytest.raises(ValueError):
        Location(*coordinates)


def test_frozen_nested_inputs_and_alias_protection(site, job):
    scenario = Scenario("custom", 0, (site,), (job,))
    for item, attribute, value in [
        (site, "pue", 2),
        (job, "duration_min", 2),
        (job.origin, "latitude", 1),
        (scenario, "seed", 2),
    ]:
        with pytest.raises(FrozenInstanceError):
            setattr(item, attribute, value)
    with pytest.raises(ValueError):
        replace(scenario, jobs=[job])
    with pytest.raises(ValueError):
        replace(scenario, assumptions=["mutable"])


def test_scenario_references_unique_ids_and_stable_order(site, job):
    earlier = replace(job, id="z", arrival_min=0)
    later = replace(job, id="a", arrival_min=2)
    scenario = Scenario("custom", 0, (site,), (later, job, earlier))
    assert [j.id for j in scenario.jobs] == ["j1", "z", "a"]
    for changes in [
        {"facilities": ()},
        {"facilities": (site, site)},
        {"jobs": (job, job)},
        {"jobs": (replace(job, eligible_facility_ids=("missing",)),)},
    ]:
        with pytest.raises(ValueError):
            replace(scenario, **changes)


def test_extreme_nonrepresentable_timeline_and_integer_rejected(job, site):
    with pytest.raises(ValueError):
        replace(job, arrival_min=1e300, duration_min=1, deadline_min=1.1e300)
    with pytest.raises(ValueError):
        replace(job, arrival_min=1e308, duration_min=1e308, deadline_min=1.7e308)
    with pytest.raises(ValueError):
        replace(site, pue=10**1000)


def test_outcomes_prevent_unassigned_consumption_and_invalid_timelines(job):
    with pytest.raises(ValueError):
        JobOutcome(
            job,
            "rejected",
            resources=ResourceUsage(it_energy_kwh=1, facility_energy_kwh=1),
            rejection_reason="no_feasible_facility",
        )
    with pytest.raises(ValueError):
        JobOutcome(
            job, "rejected", completion_min=1, rejection_reason="no_feasible_facility"
        )
    with pytest.raises(ValueError):
        JobOutcome(
            job,
            "accepted",
            "site",
            10,
            1,
            ResourceUsage(it_energy_kwh=2, facility_energy_kwh=2),
        )
    with pytest.raises(ValueError, match="ineligible"):
        JobOutcome(
            replace(job, eligible_facility_ids=()),
            "accepted",
            "site",
            10,
            1 + 10 / 60000,
            ResourceUsage(it_energy_kwh=2, facility_energy_kwh=2),
        )
