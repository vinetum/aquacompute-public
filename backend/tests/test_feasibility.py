from dataclasses import replace

import pytest
from app.simulation.engine import CapacityEngine
from app.simulation.models import ResourceUsage, Scenario


@pytest.mark.parametrize(
    "latency_cap,deadline,accepted,failures",
    [
        (10, 1 + 10 / 60000, True, ()),
        (9.999999, 10, False, ("latency",)),
        (10, 1, False, ("deadline",)),
        (10, 1 + 10 / 60000 - 1e-10, False, ("deadline",)),
    ],
)
def test_exact_latency_deadline_and_millisecond_to_minute_conversion(
    site, job, latency_cap, deadline, accepted, failures
):
    job = replace(job, max_network_latency_ms=latency_cap, deadline_min=deadline)
    engine = CapacityEngine(Scenario("custom", 0, (site,), (job,)))
    candidate = engine.evaluate_next()[0]
    assert candidate.latency_ms == 10
    assert candidate.completion_min == 1 + 10 / 60000
    assert candidate.failures == failures
    outcome = engine.decide(site.id if accepted else None)
    assert outcome.status == ("accepted" if accepted else "rejected")
    if not accepted:
        assert outcome.resources == ResourceUsage()
        assert outcome.completion_min is None and outcome.facility_id is None


def test_all_constraint_failures_reported_in_stable_order(site, job):
    job = replace(
        job,
        eligible_facility_ids=(),
        slots_required=3,
        max_network_latency_ms=0,
        deadline_min=0.5,
    )
    engine = CapacityEngine(Scenario("custom", 0, (site,), (job,)))
    assert engine.evaluate_next()[0].failures == (
        "ineligible",
        "capacity",
        "latency",
        "deadline",
    )
    outcome = engine.decide(None)
    assert outcome.rejection_reason == "no_feasible_facility"
    assert engine.available_slots(site.id) == site.capacity_slots


def test_eligibility_enforced_and_no_execution_before_arrival(site, job):
    other = replace(site, id="other")
    job = replace(job, arrival_min=5, eligible_facility_ids=("other",))
    engine = CapacityEngine(Scenario("custom", 0, (site, other), (job,)))
    assert engine.clock_min == 0
    assert engine.job_status(job.id) == "not_arrived"
    assert [c.facility_id for c in engine.evaluate_next() if c.feasible] == ["other"]
    with pytest.raises(ValueError):
        engine.decide("site")
    result = engine.decide("other")
    assert engine.clock_min == 5
    assert result.completion_min > job.arrival_min
    engine.finish()
    assert engine.job_status(job.id) == "completed"


def test_future_jobs_do_not_change_prior_capacity_decision(site, job):
    base = Scenario("custom", 0, (site,), (job,))
    extended = replace(base, jobs=(job, replace(job, id="later", arrival_min=2)))
    assert CapacityEngine(base).decide(site.id) == CapacityEngine(extended).decide(
        site.id
    )
