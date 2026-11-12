import hashlib
import math
import os
import subprocess
import sys
from dataclasses import FrozenInstanceError, replace

import pytest
from app.simulation.accounting import sum_resources
from app.simulation.compare import compare_scenario, run_comparison
from app.simulation.generator import generate_scenario
from app.simulation.latency import network_latency_ms
from app.simulation.models import Location, ResourceUsage, Scenario
from app.simulation.policies import POLICIES, ObjectiveWeights, run_policy


def test_hand_locality_versus_total_water_and_indirect_boundary(site, job):
    # 2 IT kWh. Nearby WUE=.1 but GWI=2 and PUE=1.5 -> .2+6=6.2 L.
    # Farther WUE=1, GWI=.1, PUE=1.5 -> 2+.3=2.3 L.
    near = replace(
        site, id="near", wue_l_per_kwh_it=0.1, grid_water_l_per_kwh_facility=2
    )
    far = replace(
        site,
        id="far",
        location=Location(0, 1),
        wue_l_per_kwh_it=1,
        grid_water_l_per_kwh_facility=0.1,
    )
    scenario = Scenario("hand", 0, (near, far), (job,))
    local = run_policy(scenario, "local_first")
    water = run_policy(scenario, "water_aware")
    assert local.outcomes[0].facility_id == "near"
    assert water.outcomes[0].facility_id == "far"
    assert local.totals.resources.total_water_l == pytest.approx(6.2)
    assert water.totals.resources.total_water_l == pytest.approx(2.3)
    scores = {x.candidate.facility_id: x for x in water.decisions[0].candidates}
    assert scores["near"].score == pytest.approx(6.2)
    assert scores["far"].score == pytest.approx(2.3)
    assert "modeled L" in water.decisions[0].explanation
    assert "not globally optimal" in water.decisions[0].explanation


@pytest.mark.parametrize("policy", POLICIES)
def test_exact_ties_and_input_order_do_not_change_winner(site, job, policy):
    a, b = replace(site, id="a"), replace(site, id="b")
    forward = Scenario("ties", 0, (a, b), (job,))
    reverse = replace(forward, facilities=(b, a))
    assert run_policy(forward, policy) == run_policy(reverse, policy)
    assert run_policy(forward, policy).outcomes[0].facility_id == "a"


@pytest.mark.parametrize("policy", POLICIES)
def test_equal_intensities_ties_use_latency_before_facility_id(site, job, policy):
    far = replace(site, id="a", location=Location(0, 1))
    near = replace(site, id="z")
    assert (
        run_policy(Scenario("ties", 0, (far, near), (job,)), policy)
        .outcomes[0]
        .facility_id
        == "z"
    )


@pytest.mark.parametrize(
    "weights,winner",
    [
        (ObjectiveWeights(1, 0, 0, 0), "a"),
        (ObjectiveWeights(0, 1, 0, 0), "b"),
        (ObjectiveWeights(0, 0, 1, 0), "a"),
        (ObjectiveWeights(0, 0, 0, 1), "b"),
        (ObjectiveWeights(), "b"),
    ],
)
def test_conflicting_objectives_hand_normalization(site, job, weights, winner):
    # A: water low, carbon high, cost low, latency high -> (0,1,0,1).
    # B: (1,0,1,0). Equal weights => .5 each; lower latency B breaks tie.
    a = replace(
        site,
        id="a",
        location=Location(0, 1),
        pue=1,
        wue_l_per_kwh_it=1,
        grid_water_l_per_kwh_facility=0,
        carbon_kg_per_kwh_facility=1,
        usd_per_kwh_facility=0.1,
    )
    b = replace(
        a,
        id="b",
        location=Location(0, 0),
        wue_l_per_kwh_it=3,
        carbon_kg_per_kwh_facility=0.1,
        usd_per_kwh_facility=1,
    )
    run = run_policy(
        Scenario("conflict", 0, (a, b), (job,)), "multi_objective", weights
    )
    assert run.outcomes[0].facility_id == winner
    rows = {x.candidate.facility_id: x for x in run.decisions[0].candidates}
    assert rows["a"].normalized_objectives == (0, 1, 0, 1)
    assert rows["b"].normalized_objectives == (1, 0, 1, 0)
    assert rows["a"].score == pytest.approx(
        weights.normalized[1] + weights.normalized[3]
    )
    assert rows["b"].score == pytest.approx(
        weights.normalized[0] + weights.normalized[2]
    )


def test_constant_ranges_zero_and_infeasible_candidates_do_not_affect_scaling(
    site, job
):
    a, b = replace(site, id="a"), replace(site, id="b")
    excluded = replace(site, id="excluded", wue_l_per_kwh_it=1e50)
    scenario = Scenario(
        "constant",
        0,
        (a, b, excluded),
        (replace(job, eligible_facility_ids=("a", "b")),),
    )
    run = run_policy(scenario, "multi_objective")
    assert run.outcomes[0].facility_id == "a"
    rows = run.decisions[0].candidates
    assert (
        rows[0].normalized_objectives == rows[1].normalized_objectives == (0, 0, 0, 0)
    )
    assert rows[0].score == rows[1].score == 0
    assert (
        rows[2].score
        is rows[2].normalized_objectives
        is rows[2].predicted_resources
        is None
    )
    assert rows[2].candidate.failures == ("ineligible",)


def test_multi_objective_unit_rescaling_and_weight_scale_invariance(site, job):
    a = replace(site, id="a")
    b = replace(
        site,
        id="b",
        location=Location(1, 0),
        wue_l_per_kwh_it=2,
        carbon_kg_per_kwh_facility=0.1,
        usd_per_kwh_facility=0.2,
    )
    scenario = Scenario("rescale", 0, (a, b), (job,))
    original = run_policy(scenario, "multi_objective", ObjectiveWeights(1, 2, 3, 4))
    scaled_sites = tuple(
        replace(
            s,
            wue_l_per_kwh_it=s.wue_l_per_kwh_it * 1000,
            grid_water_l_per_kwh_facility=s.grid_water_l_per_kwh_facility * 1000,
            carbon_kg_per_kwh_facility=s.carbon_kg_per_kwh_facility * 100,
            usd_per_kwh_facility=s.usd_per_kwh_facility * 100,
        )
        for s in scenario.facilities
    )
    scaled = run_policy(
        replace(scenario, facilities=scaled_sites),
        "multi_objective",
        ObjectiveWeights(10, 20, 30, 40),
    )
    assert original.outcomes[0].facility_id == scaled.outcomes[0].facility_id
    for x, y in zip(original.decisions[0].candidates, scaled.decisions[0].candidates):
        assert x.normalized_objectives == pytest.approx(y.normalized_objectives)
        assert x.score == pytest.approx(y.score)
    assert ObjectiveWeights(1e308, 1e308, 1e308, 1e308).normalized == (0.25,) * 4


def test_three_candidate_independent_normalization_oracle(site, job):
    # Hand-derived raw vectors for E_IT=2, PUE=1, zero grid water:
    # A=(2 L,.6 kg,.1 USD,far), B=(6,.2,.3,near), C=(4,1,0,one-third distance).
    a = replace(
        site,
        id="a",
        location=Location(0, 3),
        pue=1,
        wue_l_per_kwh_it=1,
        grid_water_l_per_kwh_facility=0,
        carbon_kg_per_kwh_facility=0.3,
        usd_per_kwh_facility=0.05,
    )
    b = replace(
        a,
        id="b",
        location=Location(0, 0),
        wue_l_per_kwh_it=3,
        carbon_kg_per_kwh_facility=0.1,
        usd_per_kwh_facility=0.15,
    )
    c = replace(
        a,
        id="c",
        location=Location(0, 1),
        wue_l_per_kwh_it=2,
        carbon_kg_per_kwh_facility=0.5,
        usd_per_kwh_facility=0,
    )
    run = run_policy(
        Scenario("three-way-conflict", 0, (a, b, c), (job,)),
        "multi_objective",
        ObjectiveWeights(1, 2, 3, 4),
    )
    rows = {r.candidate.facility_id: r for r in run.decisions[0].candidates}
    assert rows["a"].normalized_objectives == pytest.approx((0, 0.5, 1 / 3, 1))
    assert rows["b"].normalized_objectives == (1, 0, 1, 0)
    assert rows["c"].normalized_objectives == pytest.approx((0.5, 1, 0, 1 / 3))
    assert rows["a"].score == pytest.approx(0.6)
    assert rows["b"].score == pytest.approx(0.4)
    assert rows["c"].score == pytest.approx(23 / 60)
    assert run.outcomes[0].facility_id == "c"


@pytest.mark.parametrize("value", [-1, math.nan, math.inf, True, "1"])
def test_invalid_weights(value):
    with pytest.raises(ValueError):
        ObjectiveWeights(water=value)


def test_invalid_policy_zero_weights_and_mutation(site, job):
    with pytest.raises(ValueError):
        ObjectiveWeights(0, 0, 0, 0)
    with pytest.raises(FrozenInstanceError):
        ObjectiveWeights().water = 2
    scenario = Scenario("invalid", 0, (site,), (job,))
    for policy, weights in [
        ("unknown", None),
        ("local_first", ObjectiveWeights()),
        ("multi_objective", {}),
    ]:
        with pytest.raises(ValueError):
            run_policy(scenario, policy, weights)


@pytest.mark.parametrize("policy", POLICIES)
def test_no_feasible_work_and_deadline_denominators(site, job, policy):
    impossible = replace(
        job,
        eligible_facility_ids=(),
        slots_required=3,
        deadline_min=0.1,
        max_network_latency_ms=0,
    )
    run = run_policy(Scenario("impossible", 0, (site,), (impossible,)), policy)
    assert (
        run.jobs_completed
        == run.deadline_compliant_jobs
        == run.deadline_missed_jobs
        == 0
    )
    assert run.deadline_compliance_rate is None and run.deadline_service_rate == 0
    assert run.totals.resources == ResourceUsage()
    assert run.totals.mean_latency_ms is None
    assert run.decisions[0].candidates[0].candidate.failures == (
        "ineligible",
        "capacity",
        "latency",
        "deadline",
    )
    assert run.decisions[0].chosen_facility_id is None


@pytest.mark.parametrize("policy", POLICIES)
def test_overload_and_exact_deadline_boundary(site, job, policy):
    site = replace(site, capacity_slots=1)
    end = job.duration_min + 10 / 60000
    jobs = (
        replace(job, deadline_min=end),
        replace(job, id="j2"),
        replace(job, id="j3", arrival_min=end),
        replace(job, id="j4", arrival_min=end, max_network_latency_ms=9),
    )
    run = run_policy(Scenario("overload", 0, (site,), jobs), policy)
    assert [r.status for r in run.outcomes] == [
        "accepted",
        "rejected",
        "accepted",
        "rejected",
    ]
    assert run.jobs_completed == run.deadline_compliant_jobs == 2
    assert run.deadline_compliance_rate == 1 and run.deadline_service_rate == 0.5


@pytest.mark.parametrize("name", ["typical", "heatwave", "scarcity", "capacity"])
def test_repeated_comparison_reconciliation_and_independent_interval_oracle(name):
    scenario = generate_scenario(42, 50, name)
    snapshot = scenario.canonical_json()
    report = compare_scenario(scenario)
    assert report == compare_scenario(scenario)
    assert report.canonical_json() == compare_scenario(scenario).canonical_json()
    assert scenario.canonical_json() == snapshot
    assert all(run.scenario_hash == scenario.scenario_hash for run in report.runs)
    sites = {s.id: s for s in scenario.facilities}
    for run in report.runs:
        assert (
            sum_resources(tuple(x.resources for x in run.outcomes))
            == run.totals.resources
        )
        assert run.jobs_completed == run.totals.jobs_accepted
        assert run.deadline_missed_jobs == 0
        accepted = []
        for decision, row in zip(run.decisions, run.outcomes):
            eligible = []
            for s in scenario.facilities:
                used = sum(
                    previous.job.slots_required
                    for previous in accepted
                    if previous.facility_id == s.id
                    and previous.completion_min > row.job.arrival_min
                )
                latency = network_latency_ms(row.job.origin, s.location)
                end = row.job.arrival_min + row.job.duration_min + latency / 60000
                valid = (
                    (
                        row.job.eligible_facility_ids is None
                        or s.id in row.job.eligible_facility_ids
                    )
                    and used + row.job.slots_required <= s.capacity_slots
                    and latency <= row.job.max_network_latency_ms
                    and end <= row.job.deadline_min
                )
                recorded = next(
                    x for x in decision.candidates if x.candidate.facility_id == s.id
                )
                assert recorded.candidate.available_slots == s.capacity_slots - used
                assert recorded.candidate.feasible == valid
                if valid:
                    # Independent dimensional equations, not the scoring helper.
                    water = row.job.energy_it_kwh * (
                        s.wue_l_per_kwh_it + s.pue * s.grid_water_l_per_kwh_facility
                    )
                    eligible.append((s.id, latency, water))
            if not eligible:
                assert row.status == "rejected"
            elif run.policy in {"local_first", "water_aware"}:
                oracle = min(
                    eligible,
                    key=lambda x: (
                        (x[1], x[0])
                        if run.policy == "local_first"
                        else (x[2], x[1], x[0])
                    ),
                )
                assert row.facility_id == oracle[0]
            if row.status == "accepted":
                assert (
                    row.resources.facility_energy_kwh
                    == row.job.energy_it_kwh * sites[row.facility_id].pue
                )
                assert row.completion_min > row.job.arrival_min
                accepted.append(row)


def test_generation_once_and_independent_state(monkeypatch):
    from app.simulation import compare

    snapshots = []
    real_generate = compare.generate_scenario
    real_run = compare.run_policy

    def generate(*args):
        snapshot = real_generate(*args)
        snapshots.append(snapshot)
        return snapshot

    def run(snapshot, *args):
        assert snapshot is snapshots[0]
        return real_run(snapshot, *args)

    monkeypatch.setattr(compare, "generate_scenario", generate)
    monkeypatch.setattr(compare, "run_policy", run)
    report = run_comparison(42, 50)
    assert len(snapshots) == 1 and len(report.runs) == 3
    assert report.scenario is snapshots[0]


def test_no_lookahead_and_no_cross_policy_run_order_effect(site, job):
    first = Scenario("prefix", 0, (site,), (job,))
    later = replace(
        first, jobs=(job, replace(job, id="future", arrival_min=20, deadline_min=30))
    )
    expected = {policy: run_policy(first, policy) for policy in POLICIES}
    for policy in reversed(POLICIES):
        assert run_policy(first, policy) == expected[policy]
        extended = run_policy(later, policy)
        assert extended.outcomes[0] == expected[policy].outcomes[0]
        assert extended.decisions[0] == expected[policy].decisions[0]


def test_max_workload_all_policies_and_hash_seed_serialization():
    report = run_comparison(42, 2000, "capacity")
    assert all(
        len(run.outcomes) == 2000 and run.totals.jobs_generated == 2000
        for run in report.runs
    )
    code = "from app.simulation.compare import run_comparison; import hashlib; print(hashlib.sha256(run_comparison(42,50).canonical_json().encode()).hexdigest())"
    env = dict(os.environ, PYTHONPATH="backend")
    values = [
        subprocess.check_output(
            [sys.executable, "-c", code],
            env=dict(env, PYTHONHASHSEED=str(n)),
            text=True,
        )
        for n in [1, 97]
    ]
    assert values[0] == values[1]
    assert (
        hashlib.sha256(run_comparison(42, 50).canonical_json().encode()).hexdigest()
        == values[0].strip()
    )
