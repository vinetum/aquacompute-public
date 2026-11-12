import random
from dataclasses import replace

import pytest
from app.simulation.accounting import aggregate_outcomes
from app.simulation.engine import CapacityEngine
from app.simulation.generator import generate_scenario
from app.simulation.models import Scenario


def test_capacity_held_through_transit_and_released_at_exact_completion(site, job):
    first = replace(job, slots_required=2)
    end = 1 + 10 / 60000  # One minute plus ten milliseconds, expressed in minutes.
    before = replace(job, id="j2", arrival_min=end - 1e-8)
    exact = replace(job, id="j3", arrival_min=end, slots_required=2)
    same_time = replace(job, id="j4", arrival_min=end)
    engine = CapacityEngine(
        Scenario("custom", 0, (site,), (same_time, before, exact, first))
    )
    assert engine.job_status(first.id) == "pending"
    assert engine.job_status(exact.id) == "not_arrived"
    outcome = engine.decide(site.id)
    assert outcome.completion_min == end
    assert engine.available_slots(site.id) == 0
    assert engine.job_status(first.id) == "running"
    assert engine.evaluate_next()[0].failures == ("capacity",)
    engine.decide(None)
    assert engine.job_status(before.id) == "rejected"
    assert engine.evaluate_next()[0].available_slots == 2
    assert engine.job_status(first.id) == "completed"
    engine.decide(site.id)
    engine.decide(None)
    rows = engine.finish()
    assert len(rows) == 4
    assert engine.available_slots(site.id) == 2
    assert engine.job_status(exact.id) == "completed"
    assert engine.job_status(same_time.id) == "rejected"


def test_engine_requires_every_arrival_decision_and_no_double_assignment(site, job):
    engine = CapacityEngine(Scenario("custom", 0, (site,), (job,)))
    with pytest.raises(ValueError, match="arrivals remain"):
        engine.finish()
    assert engine.evaluate_next() == engine.evaluate_next()
    assert engine.available_slots(site.id) == 2
    with pytest.raises(ValueError):
        engine.decide(None)
    with pytest.raises(ValueError):
        engine.decide("unknown")
    assert engine.outcomes == ()
    engine.decide(site.id)
    with pytest.raises(ValueError, match="already been decided"):
        engine.decide(site.id)
    assert engine.finish() == engine.finish()
    with pytest.raises(ValueError):
        engine.job_status("unknown")


def test_empty_workload_can_finish(site):
    engine = CapacityEngine(Scenario("custom", 0, (site,), ()))
    assert engine.finish() == ()
    assert engine.clock_min == 0


def test_randomized_intervals_audited_independently_of_heap_implementation(site, job):
    # This fixture prescribes the only site; it is not a scheduling algorithm.
    rng = random.Random(1729)
    site = replace(site, capacity_slots=8)
    jobs = tuple(
        replace(
            job,
            id=f"j{i:03d}",
            arrival_min=round(rng.uniform(0, 5), 2),
            duration_min=rng.uniform(0.01, 2),
            deadline_min=20,
            slots_required=rng.randint(1, 10),
        )
        for i in range(100)
    )
    scenario = Scenario("custom", 0, (site,), jobs)
    engine = CapacityEngine(scenario)
    accepted = []
    for incoming in scenario.jobs:
        # Oracle scans accepted half-open intervals; no heap or engine state used.
        occupied = sum(
            x.job.slots_required
            for x in accepted
            if x.completion_min > incoming.arrival_min
        )
        feasible = occupied + incoming.slots_required <= 8
        candidate = engine.evaluate_next()[0]
        assert candidate.available_slots == 8 - occupied
        assert candidate.feasible == feasible
        row = engine.decide(site.id if feasible else None)
        if feasible:
            accepted.append(row)
    engine.finish()
    events = [(x.job.arrival_min, 1, x.job.slots_required) for x in accepted] + [
        (x.completion_min, 0, -x.job.slots_required) for x in accepted
    ]
    occupied = 0
    for _, _, delta in sorted(events):
        occupied += delta
        assert 0 <= occupied <= 8
    assert occupied == 0


def test_independent_sites_and_same_time_release(site, job):
    a, b = (
        replace(site, id="a", capacity_slots=1),
        replace(site, id="b", capacity_slots=1),
    )
    jobs = (
        job,
        replace(job, id="j2"),
        replace(job, id="j3", arrival_min=1 + 10 / 60000),
    )
    engine = CapacityEngine(Scenario("custom", 0, (b, a), jobs))
    engine.decide("b")
    assert engine.available_slots("a") == 1
    engine.decide("a")
    assert all(c.available_slots == 1 for c in engine.evaluate_next())
    engine.decide("a")
    engine.finish()


def test_upper_bound_generated_jobs_all_decided_and_resources_reconcile():
    original = generate_scenario(42, 2000, "capacity")
    # Prescribed one-site admission stress fixture. Eligibility remains unconstrained.
    scenario = replace(original, facilities=(original.facilities[0],))
    engine = CapacityEngine(scenario)
    for _ in scenario.jobs:
        candidate = engine.evaluate_next()[0]
        engine.decide(candidate.facility_id if candidate.feasible else None)
    rows = engine.finish()
    assert len(rows) == 2000
    assert all(
        engine.job_status(row.job.id) in {"completed", "rejected"} for row in rows
    )
    totals = aggregate_outcomes(rows, scenario)
    assert totals.jobs_accepted + totals.jobs_rejected == 2000
    assert totals.resources == totals.by_facility[0].resources
