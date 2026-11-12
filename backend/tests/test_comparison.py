import json
from dataclasses import replace

import pytest
from app.simulation.compare import compare_runs, compare_scenario
from app.simulation.models import Location, Scenario
from app.simulation.policies import ObjectiveWeights, run_policy


def two_job_fixture(site, job, restricted=False):
    a = replace(
        site,
        id="a",
        location=Location(0, 0),
        capacity_slots=1,
        pue=1,
        wue_l_per_kwh_it=1,
        grid_water_l_per_kwh_facility=0,
    )
    b = replace(a, id="b", location=Location(0, 10), wue_l_per_kwh_it=2)
    first = replace(
        job,
        id="j1",
        origin=b.location,
        duration_min=10,
        deadline_min=30,
        energy_it_kwh=1,
    )
    second = replace(
        job,
        id="j2",
        origin=a.location,
        arrival_min=1,
        deadline_min=30,
        energy_it_kwh=100,
        eligible_facility_ids=("a",) if restricted else None,
    )
    return Scenario("counterexample", 0, (a, b), (first, second))


def test_greedy_water_can_be_worse_with_strict_parity(site, job):
    scenario = two_job_fixture(site, job)
    report = compare_scenario(scenario)
    baseline, water, _ = report.runs
    pair = report.comparisons[0]
    # Baseline: small job B=2L, large job A=100L. Greedy: A=1L, B=200L.
    assert baseline.totals.resources.total_water_l == 102
    assert water.totals.resources.total_water_l == 201
    assert pair.service_parity and pair.shared_job_ids == ("j1", "j2")
    assert pair.water_difference_l == -99
    assert pair.headline_total_water_change_pct == pytest.approx(-99 / 102 * 100)
    assert pair.matched_water_change_pct == pair.headline_total_water_change_pct


def test_lower_throughput_suppresses_aggregate_savings(site, job):
    scenario = two_job_fixture(site, job, restricted=True)
    report = compare_scenario(scenario)
    pair = report.comparisons[0]
    assert (pair.baseline_jobs_completed, pair.candidate_jobs_completed) == (2, 1)
    assert not pair.service_parity and pair.shared_job_ids == ("j1",)
    assert pair.water_difference_l is pair.headline_total_water_change_pct is None
    assert pair.matched_baseline_resources.total_water_l == 2
    assert pair.matched_candidate_resources.total_water_l == 1
    assert pair.matched_water_change_pct == 50
    assert pair.matched_basis == "shared completed jobs only"
    assert "different_completed_jobs_compare_with_care" in pair.warnings
    assert (
        "matched_subset_is_not_an_unbiased_full_service_counterfactual" in pair.warnings
    )
    payload = json.loads(report.canonical_json())
    assert payload["comparisons"][0]["headline_total_water_change_pct"] is None
    assert payload["runs"][1]["totals"]["resources"]["total_water_l"] == 1


def test_equal_counts_different_ids_are_not_service_parity(site, job):
    scenario = two_job_fixture(site, job, restricted=True)
    third = replace(
        scenario.jobs[1], id="j3", eligible_facility_ids=("b",), energy_it_kwh=1
    )
    scenario = replace(scenario, jobs=scenario.jobs + (third,))
    report = compare_scenario(scenario)
    pair = report.comparisons[0]
    assert pair.baseline_jobs_completed == pair.candidate_jobs_completed == 2
    assert not pair.service_parity and pair.shared_job_count == 1
    assert pair.water_difference_l is pair.headline_total_water_change_pct is None


def test_identical_intensities_zero_change_and_zero_baseline(site, job):
    equal = replace(site, id="other", location=Location(0, 1))
    report = compare_scenario(Scenario("equal", 0, (site, equal), (job,)))
    assert all(
        p.service_parity
        and p.water_difference_l == 0
        and p.headline_total_water_change_pct == 0
        for p in report.comparisons
    )
    zeros = tuple(
        replace(s, wue_l_per_kwh_it=0, grid_water_l_per_kwh_facility=0)
        for s in (site, equal)
    )
    report = compare_scenario(Scenario("zero", 0, zeros, (job,)))
    for pair in report.comparisons:
        assert pair.service_parity and pair.water_difference_l == 0
        assert (
            pair.headline_total_water_change_pct
            is pair.matched_water_change_pct
            is None
        )
        assert "baseline_water_zero_percentage_undefined" in pair.warnings
    json.loads(report.canonical_json(), parse_constant=lambda value: pytest.fail(value))


def test_all_rejected_empty_inputs_and_no_shared_jobs(site, job):
    scenario = Scenario("reject", 0, (site,), (replace(job, max_network_latency_ms=0),))
    for s in [scenario, replace(scenario, jobs=())]:
        report = compare_scenario(s)
        for pair in report.comparisons:
            assert pair.service_parity and pair.shared_job_count == 0
            assert (
                pair.matched_water_difference_l is pair.matched_water_change_pct is None
            )
            assert "no_completed_jobs" in pair.warnings


def test_incompatible_inputs_or_forged_summary_rejected(site, job):
    scenario = Scenario("correct", 0, (site,), (job,))
    local = run_policy(scenario, "local_first")
    water = run_policy(scenario, "water_aware")
    other = replace(scenario, jobs=(replace(job, energy_it_kwh=3),))
    with pytest.raises(ValueError, match="different scientific inputs"):
        compare_runs(scenario, local, run_policy(other, "water_aware"))
    with pytest.raises(ValueError, match="completion counts"):
        compare_runs(scenario, local, replace(water, jobs_completed=0))
    with pytest.raises(ValueError, match="deadline counts"):
        compare_runs(scenario, local, replace(water, deadline_compliant_jobs=0))


def test_experiment_identity_covers_weights_but_input_identity_does_not(site, job):
    scenario = Scenario("weights", 0, (site,), (job,))
    a = compare_scenario(scenario, ObjectiveWeights())
    b = compare_scenario(scenario, ObjectiveWeights(1, 0, 0, 0))
    c = compare_scenario(scenario, ObjectiveWeights(2, 2, 2, 2))
    assert a.scenario_hash == b.scenario_hash == c.scenario_hash
    assert a.experiment_hash != b.experiment_hash
    assert a.experiment_hash == c.experiment_hash


@pytest.mark.parametrize("baseline_water", [0, 1e-300, 1])
def test_multi_objective_can_increase_water_and_percent_is_finite_or_undefined(
    site, job, baseline_water
):
    near = replace(
        site,
        id="near",
        pue=1,
        wue_l_per_kwh_it=baseline_water,
        grid_water_l_per_kwh_facility=0,
        carbon_kg_per_kwh_facility=1,
    )
    far = replace(
        near,
        id="far",
        location=Location(0, 1),
        wue_l_per_kwh_it=1e300 if baseline_water == 1e-300 else 2,
        carbon_kg_per_kwh_facility=0,
    )
    scenario = Scenario("conflicting-water-carbon", 0, (near, far), (job,))
    report = compare_scenario(scenario, ObjectiveWeights(0, 1, 0, 0))
    pair = report.comparisons[1]
    assert pair.service_parity and pair.water_difference_l < 0
    if baseline_water == 1:
        assert pair.headline_total_water_change_pct == -100
    else:
        assert pair.headline_total_water_change_pct is None
        assert any(
            "undefined" in w or "outside_finite_range" in w for w in pair.warnings
        )
    json.loads(report.canonical_json(), parse_constant=lambda value: pytest.fail(value))
