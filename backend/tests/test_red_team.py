"""Stage 08 counterexamples with independently calculated, invented inputs.

These are research tests, never dashboard presets or measured facility results.
Expected liters below are hand/Decimal calculations, not production helper calls.
"""

from dataclasses import replace
from decimal import Decimal
from itertools import product

import pytest
from app.simulation.compare import compare_scenario
from app.simulation.models import Facility, Job, Location, Scenario
from app.simulation.policies import POLICIES, ObjectiveWeights, run_policy


def site(id, longitude, wue, grid=0, pue=1):
    return Facility(
        id, "Fictional review site", Location(0, longitude), 1, pue, wue, grid, 0.2, 0.1
    )


def job(id, longitude, arrival=0, energy=2, eligible=None):
    return Job(id, Location(0, longitude), arrival, 10, 30, energy, 1, 1000, eligible)


def test_locality_baseline_can_select_the_thirstier_site():
    scenario = Scenario(
        "review-locality",
        0,
        (site("near", 0, 2, 0.2, 1.3), site("far", 1, 0.4, 0.2, 1.3)),
        (job("one", 0),),
    )
    report = compare_scenario(scenario)
    baseline, water = report.runs[:2]
    # 2 * (2 + 1.3 * .2) = 4.52; 2 * (.4 + 1.3 * .2) = 1.32.
    assert baseline.outcomes[0].facility_id == "near"
    assert water.outcomes[0].facility_id == "far"
    assert baseline.totals.resources.total_water_l == pytest.approx(4.52)
    assert water.totals.resources.total_water_l == pytest.approx(1.32)
    assert report.comparisons[0].service_parity


def test_lower_direct_wue_can_lose_once_grid_water_is_counted():
    scenario = Scenario(
        "review-grid",
        0,
        (site("low-wue", 0, 0.05, 3, 2), site("low-total", 1, 1.2, 0.2, 2)),
        (job("one", 0, energy=3),),
    )
    baseline, water = compare_scenario(scenario).runs[:2]
    # Decimal oracle explicitly keeps IT/facility denominators separate.
    expected_near = Decimal(3) * Decimal(".05") + Decimal(6) * Decimal(3)
    expected_far = Decimal(3) * Decimal("1.2") + Decimal(6) * Decimal(".2")
    assert expected_near == Decimal("18.15") and expected_far == Decimal("4.8")
    assert baseline.outcomes[0].facility_id == "low-wue"
    assert water.outcomes[0].facility_id == "low-total"
    assert baseline.totals.resources.direct_water_l == pytest.approx(0.15)
    assert baseline.totals.resources.indirect_water_l == 18
    assert baseline.totals.resources.total_water_l == float(expected_near)
    assert water.totals.resources.total_water_l == float(expected_far)


def contention_scenario(*, eligibility):
    jobs = (job("one", 1), job("two", 0, 1, 40, ("a",) if eligibility else None))
    if eligibility:
        jobs += (job("three", 1, 1.5, 10, ("b",)),)
    return Scenario("review-contention", 0, (site("a", 0, 0.5), site("b", 1, 2)), jobs)


def test_equal_counts_different_ids_suppress_apparent_overall_saving():
    report = compare_scenario(contention_scenario(eligibility=True))
    baseline, water = report.runs[:2]
    pair = report.comparisons[0]
    assert baseline.jobs_completed == water.jobs_completed == 2
    assert {r.job.id for r in baseline.outcomes if r.status == "accepted"} == {
        "one",
        "two",
    }
    assert {r.job.id for r in water.outcomes if r.status == "accepted"} == {
        "one",
        "three",
    }
    assert baseline.totals.resources.total_water_l == 24
    assert water.totals.resources.total_water_l == 21
    assert baseline.totals.resources.it_energy_kwh == 42
    assert water.totals.resources.it_energy_kwh == 12
    assert not pair.service_parity
    assert pair.water_difference_l is pair.headline_total_water_change_pct is None
    assert pair.shared_job_ids == ("one",)
    assert pair.matched_baseline_resources.total_water_l == 4
    assert pair.matched_candidate_resources.total_water_l == 1
    assert (
        pair.matched_water_change_pct == 75
    )  # Selected subset only, not 12.5% overall.
    assert (
        "matched_subset_is_not_an_unbiased_full_service_counterfactual" in pair.warnings
    )


def test_exhaustive_two_job_oracle_falsifies_global_greedy_optimality():
    scenario = contention_scenario(eligibility=False)
    # Both jobs overlap for their entire arrival window. Capacity one at each
    # site means distinct assignments are the only full-service possibilities.
    oracle = []
    for assignment in product(("a", "b"), repeat=2):
        if assignment[0] != assignment[1]:
            intensity = {"a": Decimal(".5"), "b": Decimal(2)}
            oracle.append(
                sum(
                    e * intensity[s]
                    for e, s in zip((Decimal(2), Decimal(40)), assignment)
                )
            )
    assert sorted(oracle) == [Decimal(24), Decimal(81)]
    report = compare_scenario(scenario)
    baseline, water = report.runs[:2]
    assert baseline.totals.resources.total_water_l == float(min(oracle))
    assert water.totals.resources.total_water_l == float(max(oracle))
    assert report.comparisons[0].service_parity
    assert report.comparisons[0].water_difference_l == -57
    assert report.comparisons[0].headline_total_water_change_pct == -237.5


def test_policy_order_and_input_order_cannot_contaminate_the_snapshot():
    scenario = contention_scenario(eligibility=True)
    before = scenario.canonical_json()
    expected = {p: run_policy(scenario, p) for p in POLICIES}
    reordered = replace(
        scenario,
        facilities=tuple(reversed(scenario.facilities)),
        jobs=tuple(reversed(scenario.jobs)),
    )
    for policy in reversed(POLICIES):
        assert run_policy(reordered, policy) == expected[policy]
    assert reordered.canonical_json() == scenario.canonical_json() == before


def test_pue_changes_grid_water_but_not_the_it_denominated_direct_proxy():
    scenario = Scenario(
        "review-pue", 0, (site("a", 0, 0.4, 0.3),), (job("one", 0, energy=5),)
    )
    first = run_policy(scenario, "water_aware").totals.resources
    doubled = replace(scenario, facilities=(replace(scenario.facilities[0], pue=2),))
    second = run_policy(doubled, "water_aware").totals.resources
    assert first.direct_water_l == second.direct_water_l == 2
    assert first.indirect_water_l == 1.5 and second.indirect_water_l == 3
    assert second.facility_energy_kwh == 2 * first.facility_energy_kwh == 10


def test_extreme_weight_underflow_is_a_documented_float_limitation():
    # Diagnostic, not an endorsement of exact preference preservation. The
    # existing v1 contract uses binary64 and already tests subnormal rounding.
    scenario = Scenario(
        "review-weight-range",
        0,
        (site("near-thirsty", 0, 2), site("far-dry", 1, 0.5)),
        (job("one", 0),),
    )
    weights = ObjectiveWeights(water=1e-300, carbon=1e300, cost=0, latency=0)
    # Carbon is identical, so any strictly positive exact water weight would
    # prefer far-dry. Binary64 normalizing the 1e-600 ratio loses that preference.
    assert Decimal("1e-300") / Decimal("1e300") > 0
    assert weights.normalized == (0, 1, 0, 0)
    assert (
        run_policy(scenario, "multi_objective", weights).outcomes[0].facility_id
        == "near-thirsty"
    )
    assert (
        run_policy(scenario, "multi_objective", ObjectiveWeights(1, 0, 0, 0))
        .outcomes[0]
        .facility_id
        == "far-dry"
    )
