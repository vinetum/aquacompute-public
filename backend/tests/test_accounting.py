import math
from dataclasses import replace

import pytest
from app.simulation.accounting import (
    aggregate_outcomes,
    estimate_resources,
    sum_resources,
)
from app.simulation.engine import CapacityEngine
from app.simulation.models import Location, ResourceUsage, Scenario


def test_independent_hand_calculation_units(site, job):
    # 2 IT kWh, PUE=1.5, WUE=0.4 L/IT kWh, grid=0.2 L/facility kWh.
    result = estimate_resources(job, site)
    assert result.it_energy_kwh == 2
    assert result.facility_energy_kwh == 3
    assert result.direct_water_l == pytest.approx(0.8, abs=1e-12)
    assert result.indirect_water_l == pytest.approx(0.6, abs=1e-12)
    assert result.total_water_l == pytest.approx(1.4, abs=1e-12)
    assert result.carbon_kg_co2e == pytest.approx(0.9, abs=1e-12)
    assert result.electricity_cost_usd == pytest.approx(0.3, abs=1e-12)


def test_pue_changes_facility_energy_grid_water_carbon_cost_not_direct(site, job):
    a, b = estimate_resources(job, site), estimate_resources(job, replace(site, pue=3))
    assert b.direct_water_l == a.direct_water_l
    assert b.it_energy_kwh == a.it_energy_kwh
    for name in [
        "facility_energy_kwh",
        "indirect_water_l",
        "carbon_kg_co2e",
        "electricity_cost_usd",
    ]:
        assert getattr(b, name) == 2 * getattr(a, name)


def test_lower_direct_wue_can_have_higher_total_water(site, job):
    high_grid = replace(site, wue_l_per_kwh_it=0.1, grid_water_l_per_kwh_facility=2)
    low_grid = replace(site, wue_l_per_kwh_it=1, grid_water_l_per_kwh_facility=0.1)
    high, low = estimate_resources(job, high_grid), estimate_resources(job, low_grid)
    assert high.direct_water_l == pytest.approx(0.2)
    assert high.total_water_l == pytest.approx(6.2)
    assert low.direct_water_l == pytest.approx(2)
    assert low.total_water_l == pytest.approx(2.3)
    assert (
        high.direct_water_l < low.direct_water_l
        and high.total_water_l > low.total_water_l
    )


def test_zero_site_water_still_has_grid_water_and_zero_all_is_valid(site, job):
    assert estimate_resources(
        job, replace(site, wue_l_per_kwh_it=0)
    ).total_water_l == pytest.approx(0.6)
    assert (
        estimate_resources(
            job, replace(site, wue_l_per_kwh_it=0, grid_water_l_per_kwh_facility=0)
        ).total_water_l
        == 0
    )


def test_aggregate_job_site_run_reconciliation_and_rejected_zero(site, job):
    second_site = replace(site, id="other", pue=2, wue_l_per_kwh_it=1)
    jobs = (job, replace(job, id="j2"), replace(job, id="j3", max_network_latency_ms=0))
    scenario = Scenario("custom", 0, (site, second_site), jobs)
    engine = CapacityEngine(scenario)
    engine.decide(site.id)
    engine.decide(second_site.id)
    rejected = engine.decide(None)
    assert rejected.resources == ResourceUsage()
    rows = engine.finish()
    summary = aggregate_outcomes(rows, scenario)
    assert (summary.jobs_generated, summary.jobs_accepted, summary.jobs_rejected) == (
        3,
        2,
        1,
    )
    assert summary.acceptance_rate == 2 / 3
    assert summary.resources == sum_resources(tuple(x.resources for x in rows))
    assert summary.resources == sum_resources(
        tuple(x.resources for x in summary.by_facility)
    )
    by_site = {entry.facility_id: entry for entry in summary.by_facility}
    assert by_site[site.id].resources == rows[0].resources
    assert by_site[second_site.id].resources == rows[1].resources
    assert summary.resources.total_water_l == pytest.approx(4.2, abs=1e-12)
    assert summary.water_per_it_kwh == pytest.approx(1.05)
    assert (
        summary.mean_latency_ms
        == summary.p95_latency_ms
        == summary.max_latency_ms
        == 10
    )
    with pytest.raises(ValueError):
        aggregate_outcomes(rows + (rows[0],), scenario)
    with pytest.raises(ValueError):
        aggregate_outcomes(rows, replace(scenario, facilities=(site,)))
    with pytest.raises(ValueError):
        aggregate_outcomes(
            (
                replace(
                    rows[0], resources=replace(rows[0].resources, direct_water_l=999)
                ),
            )
            + rows[1:],
            scenario,
        )
    with pytest.raises(ValueError, match="complete set"):
        aggregate_outcomes(rows[:1], scenario)
    with pytest.raises(ValueError, match="inputs differ"):
        aggregate_outcomes(
            (replace(rows[0], job=replace(rows[0].job, max_network_latency_ms=999)),)
            + rows[1:],
            scenario,
        )


def test_empty_and_all_rejected_denominators_are_defined(site, job):
    empty = aggregate_outcomes((), Scenario("custom", 0, (site,), ()))
    assert empty.resources == ResourceUsage()
    assert empty.acceptance_rate is None and empty.water_per_it_kwh is None
    assert empty.mean_latency_ms is empty.p95_latency_ms is empty.max_latency_ms is None
    scenario = Scenario("custom", 0, (site,), (replace(job, eligible_facility_ids=()),))
    engine = CapacityEngine(scenario)
    rejected = aggregate_outcomes((engine.decide(None),), scenario)
    assert rejected.acceptance_rate == 0
    assert rejected.water_per_it_kwh is None and rejected.resources == ResourceUsage()


def test_arithmetic_overflow_is_rejected_without_partial_admission(site, job):
    huge = replace(site, pue=1e308)
    engine = CapacityEngine(Scenario("custom", 0, (huge,), (job,)))
    with pytest.raises(ValueError):
        engine.decide(site.id)
    assert engine.outcomes == ()
    assert engine.available_slots(site.id) == site.capacity_slots
    with pytest.raises(ValueError):
        ResourceUsage(direct_water_l=1e308, indirect_water_l=1e308)
    with pytest.raises(ValueError):
        sum_resources((ResourceUsage(direct_water_l=1e308),) * 2)
    with pytest.raises(ValueError, match="water_per_it_kwh"):
        ResourceUsage(
            it_energy_kwh=5e-324, facility_energy_kwh=5e-324, direct_water_l=1
        )


def test_latency_summary_nearest_rank_p95_over_accepted_jobs(site, job):
    # Equatorial degree distances have independent analytic lengths R*pi/180.
    site = replace(site, capacity_slots=20)
    jobs = tuple(replace(job, id=f"j{i:02d}", origin=Location(0, i)) for i in range(20))
    scenario = Scenario("custom", 0, (site,), jobs)
    engine = CapacityEngine(scenario)
    for _ in jobs:
        engine.decide(site.id)
    totals = aggregate_outcomes(engine.finish(), scenario)
    expected = [10 + 0.02 * 6371.0088 * math.pi / 180 * i for i in range(20)]
    assert totals.mean_latency_ms == pytest.approx(sum(expected) / 20, abs=1e-10)
    assert totals.p95_latency_ms == pytest.approx(expected[18], abs=1e-10)
    assert totals.max_latency_ms == pytest.approx(expected[19], abs=1e-10)


@pytest.mark.parametrize("value", [math.nan, math.inf, -1, True])
def test_resource_totals_reject_nonphysical_or_coerced_values(value):
    with pytest.raises(ValueError):
        ResourceUsage(direct_water_l=value)
