"""Independent Decimal equations and generated arrival-ledger scheduling oracle.

Invented test inputs, not real workload observations. Uses a local seeded RNG;
no production scoring/capacity/latency helper is used to build the oracle.
"""

import math
import random
from dataclasses import replace
from decimal import Decimal, localcontext

import pytest
from app.simulation.accounting import aggregate_outcomes, estimate_resources
from app.simulation.compare import _percent, compare_scenario
from app.simulation.models import Facility, Job, JobOutcome, Location, Scenario
from app.simulation.policies import POLICIES, ObjectiveWeights, run_policy


def decimal_resources(job, site):
    def d(value):
        return Decimal(str(value))

    e, p = d(job.energy_it_kwh), d(site.pue)
    direct, indirect = (
        e * d(site.wue_l_per_kwh_it),
        e * p * d(site.grid_water_l_per_kwh_facility),
    )
    return dict(
        it_energy_kwh=e,
        facility_energy_kwh=e * p,
        direct_water_l=direct,
        indirect_water_l=indirect,
        total_water_l=direct + indirect,
        carbon_kg_co2e=e * p * d(site.carbon_kg_per_kwh_facility),
        electricity_cost_usd=e * p * d(site.usd_per_kwh_facility),
    )


def test_second_hand_reference_with_independent_geometry(site, job):
    site = replace(
        site,
        pue=1.75,
        wue_l_per_kwh_it=0.3,
        grid_water_l_per_kwh_facility=0.4,
        carbon_kg_per_kwh_facility=0.2,
        usd_per_kwh_facility=0.07,
    )
    job = replace(job, origin=Location(0, 1), energy_it_kwh=2.5)
    run = run_policy(Scenario("hand-qa", 0, (site,), (job,)), "water_aware")
    expected = dict(
        it_energy_kwh=2.5,
        facility_energy_kwh=4.375,
        direct_water_l=0.75,
        indirect_water_l=1.75,
        total_water_l=2.5,
        carbon_kg_co2e=0.875,
        electricity_cost_usd=0.30625,
    )
    for field, value in expected.items():
        assert getattr(run.totals.resources, field) == pytest.approx(
            value, rel=1e-14, abs=1e-14
        )
    assert run.outcomes[0].latency_ms == pytest.approx(
        10 + 0.02 * 6371.0088 * math.pi / 180, abs=1e-12
    )


@pytest.mark.parametrize("kind", ["capacity", "geometry"])
def test_aggregation_refuses_physically_impossible_forged_records(site, job, kind):
    site = replace(site, capacity_slots=1)
    jobs = (
        (replace(job, id="a"), replace(job, id="b")) if kind == "capacity" else (job,)
    )
    scenario = Scenario("forged-qa", 0, (site,), jobs)
    latency = 10 if kind == "capacity" else 0
    rows = tuple(
        JobOutcome(
            j,
            "accepted",
            site.id,
            latency,
            j.arrival_min + j.duration_min + latency / 60000,
            estimate_resources(j, site),
        )
        for j in jobs
    )
    with pytest.raises(ValueError):
        aggregate_outcomes(rows, scenario)


@pytest.mark.parametrize(
    "baseline,candidate",
    [
        (0, 0),
        (0, 1),
        (1, 0),
        (1, 1),
        (1, 2),
        (1e-300, 2e-300),
        (1e300, 2e300),
        (1e-300, 1e300),
    ],
)
def test_percent_against_decimal_and_overflow_contract(baseline, candidate):
    with localcontext() as ctx:
        ctx.prec = 80
        expected = (
            (Decimal(str(baseline)) - Decimal(str(candidate)))
            / Decimal(str(baseline))
            * 100
            if baseline
            else None
        )
    actual = _percent(baseline, candidate)
    if expected is None or abs(expected) > Decimal(
        str(float.fromhex("0x1.fffffffffffffp+1023"))
    ):
        assert actual is None
    else:
        assert actual == pytest.approx(float(expected), rel=1e-14, abs=1e-14)


@pytest.mark.parametrize("seed", range(25))
def test_generated_constraints_rankings_and_conservation(seed):
    rng = random.Random(seed)
    sites = tuple(
        Facility(
            f"s{i}",
            f"Invented QA {i}",
            Location(0, i * 10),
            rng.randint(1, 4),
            rng.choice([1, 1.5, 2]),
            rng.choice([0, 0.25, 0.5, 1, 2]),
            rng.choice([0, 0.25, 0.5]),
            rng.choice([0, 0.125, 0.5]),
            rng.choice([0, 0.125, 0.25]),
        )
        for i in range(3)
    )
    jobs = tuple(
        Job(
            f"j{i:02}",
            Location(0, rng.choice([0, 10, 20])),
            arrival := rng.choice([0, 0.5, 1, 2, 3, 4]),
            duration := rng.choice([0.25, 0.5, 1, 2, 4]),
            arrival + duration + rng.choice([0.00005, 0.001, 0.5, 5]),
            rng.choice([0.125, 1, 4]),
            rng.choice([1, 2, 4]),
            rng.choice([0, 10, 35, 100]),
            rng.choice([None, (), ("s0",), ("s1", "s2")]),
        )
        for i in range(20)
    )
    scenario = Scenario("generative-qa", seed, sites, jobs)
    canonical = scenario.canonical_json()
    report = compare_scenario(scenario, ObjectiveWeights(1, 2, 3, 4))
    for run in report.runs:
        ledger = []
        for job, row, decision in zip(
            scenario.jobs, run.outcomes, run.decisions, strict=True
        ):
            options = []
            for site in scenario.facilities:
                occupied = sum(
                    j.slots_required
                    for j, s, end in ledger
                    if s == site.id and end > job.arrival_min
                )
                # All points lie on the equator, <180 degrees apart: analytic arc.
                latency = 10 + 0.02 * 6371.0088 * math.pi / 180 * abs(
                    job.origin.longitude - site.location.longitude
                )
                recorded = next(
                    c for c in decision.candidates if c.candidate.facility_id == site.id
                )
                assert recorded.candidate.latency_ms == pytest.approx(
                    latency, abs=1e-12
                )
                assert (
                    recorded.candidate.available_slots == site.capacity_slots - occupied
                )
                # Use the independently verified represented latency for exact float boundary/tie semantics.
                latency = recorded.candidate.latency_ms
                completion = job.arrival_min + job.duration_min + latency / 60000
                valid = (
                    (
                        job.eligible_facility_ids is None
                        or site.id in job.eligible_facility_ids
                    )
                    and occupied + job.slots_required <= site.capacity_slots
                    and latency <= job.max_network_latency_ms
                    and completion <= job.deadline_min
                )
                assert recorded.candidate.feasible == valid
                if valid:
                    values = decimal_resources(job, site)
                    raw = tuple(
                        float(values[k])
                        for k in [
                            "total_water_l",
                            "carbon_kg_co2e",
                            "electricity_cost_usd",
                        ]
                    ) + (latency,)
                    options.append((site, latency, completion, raw))
            if not options:
                assert row.status == "rejected" and row.facility_id is None
                assert all(
                    getattr(row.resources, k) == 0
                    for k in decimal_resources(job, sites[0])
                )
                continue
            if run.policy == "multi_objective":
                columns = list(zip(*(o[3] for o in options)))
                bounds = [(min(col), max(col)) for col in columns]
                weights = (0.1, 0.2, 0.3, 0.4)
                scores = [
                    math.fsum(
                        w * ((x - lo) / (hi - lo) if hi > lo else 0)
                        for w, x, (lo, hi) in zip(weights, o[3], bounds)
                    )
                    for o in options
                ]
            else:
                scores = [
                    o[1] if run.policy == "local_first" else o[3][0] for o in options
                ]
            winner = min(
                zip(options, scores),
                key=lambda pair: (pair[1], pair[0][1], pair[0][0].id),
            )[0]
            assert row.status == "accepted" and row.facility_id == winner[0].id
            assert row.completion_min == winner[2]
            for k, expected in decimal_resources(job, winner[0]).items():
                assert getattr(row.resources, k) == float(expected)
            ledger.append((job, row.facility_id, row.completion_min))
        for field in decimal_resources(jobs[0], sites[0]):
            expected = sum(
                (
                    decimal_resources(
                        row.job, next(s for s in sites if s.id == row.facility_id)
                    )[field]
                    for row in run.outcomes
                    if row.status == "accepted"
                ),
                Decimal(0),
            )
            assert getattr(run.totals.resources, field) == float(expected)
        assert run.jobs_completed == len(ledger) and run.deadline_missed_jobs == 0
    baseline = report.runs[0]
    left = {row.job.id for row in baseline.outcomes if row.status == "accepted"}
    for candidate, pair in zip(report.runs[1:], report.comparisons, strict=True):
        right = {row.job.id for row in candidate.outcomes if row.status == "accepted"}
        assert pair.service_parity == (left == right)
        assert set(pair.shared_job_ids) == left & right
        if left != right:
            assert (
                pair.water_difference_l is pair.headline_total_water_change_pct is None
            )
    assert scenario.canonical_json() == canonical
    for policy in reversed(POLICIES):
        assert run_policy(
            scenario,
            policy,
            ObjectiveWeights(1, 2, 3, 4) if policy == "multi_objective" else None,
        ) == next(r for r in report.runs if r.policy == policy)


@pytest.mark.parametrize("policy", POLICIES)
@pytest.mark.parametrize(
    "direction,accepted", [(-math.inf, False), (None, True), (math.inf, True)]
)
def test_release_boundary_one_ulp_on_each_side(site, job, policy, direction, accepted):
    site = replace(site, capacity_slots=1)
    end = job.arrival_min + job.duration_min + 10 / 60000
    arrival = end if direction is None else math.nextafter(end, direction)
    second = replace(job, id="second", arrival_min=arrival)
    run = run_policy(Scenario("ulp-qa", 0, (site,), (job, second)), policy)
    assert (run.outcomes[1].status == "accepted") == accepted
