"""Policy-neutral arrival-time admission and event-driven capacity bookkeeping.

The caller specifies a facility after inspecting candidates. There is no choice
algorithm, queue, preemption, migration, lookahead or scheduler comparison here.
"""

import heapq
import math

from .accounting import estimate_resources
from .latency import network_latency_ms
from .models import Candidate, Job, JobOutcome, Scenario


class CapacityEngine:
    def __init__(self, scenario: Scenario):
        self._scenario = scenario
        self._sites = {s.id: s for s in scenario.facilities}
        self._jobs = {j.id: j for j in scenario.jobs}
        self._heaps: dict[str, list[tuple[float, str, int]]] = {
            s.id: [] for s in scenario.facilities
        }
        self._occupied = {s.id: 0 for s in scenario.facilities}
        self._outcomes: dict[str, JobOutcome] = {}
        self._index = 0
        self._clock = 0.0

    @property
    def scenario(self) -> Scenario:
        return self._scenario

    @property
    def clock_min(self) -> float:
        return self._clock

    @property
    def next_job(self) -> Job | None:
        return (
            self.scenario.jobs[self._index]
            if self._index < len(self.scenario.jobs)
            else None
        )

    @property
    def outcomes(self) -> tuple[JobOutcome, ...]:
        return tuple(self._outcomes.values())

    def available_slots(self, facility_id: str) -> int:
        return self._sites[facility_id].capacity_slots - self._occupied[facility_id]

    def _advance(self, when: float) -> None:
        if when < self._clock:
            raise ValueError("Simulation time cannot move backwards")
        for site_id, heap in self._heaps.items():
            while heap and heap[0][0] <= when:
                _, _, slots = heapq.heappop(heap)
                self._occupied[site_id] -= slots
        self._clock = when

    def evaluate_next(self) -> tuple[Candidate, ...]:
        job = self.next_job
        if job is None:
            raise ValueError("All jobs have already been decided")
        self._advance(job.arrival_min)
        candidates = []
        for site in self.scenario.facilities:
            latency = network_latency_ms(job.origin, site.location)
            completion = job.arrival_min + job.duration_min + latency / 60000
            failures = []
            if (
                job.eligible_facility_ids is not None
                and site.id not in job.eligible_facility_ids
            ):
                failures.append("ineligible")
            if job.slots_required > self.available_slots(site.id):
                failures.append("capacity")
            if latency > job.max_network_latency_ms:
                failures.append("latency")
            if not math.isfinite(completion) or completion > job.deadline_min:
                failures.append("deadline")
            candidates.append(
                Candidate(
                    site.id,
                    self.available_slots(site.id),
                    latency,
                    completion,
                    tuple(failures),
                )
            )
        return tuple(candidates)

    def decide(self, facility_id: str | None) -> JobOutcome:
        """Book a caller-specified feasible site, or reject only if none is feasible."""
        candidates = self.evaluate_next()
        job = self.next_job
        if facility_id is None:
            if any(c.feasible for c in candidates):
                raise ValueError("Cannot reject a job with a feasible facility")
            outcome = JobOutcome(
                job, "rejected", rejection_reason="no_feasible_facility"
            )
        else:
            candidate = next(
                (c for c in candidates if c.facility_id == facility_id), None
            )
            if candidate is None or not candidate.feasible:
                raise ValueError("Selected facility is unknown or infeasible")
            # Validate arithmetic/outcome before mutating capacity; overflow must
            # not leave a partially admitted job or occupied slots behind.
            resources = estimate_resources(job, self._sites[facility_id])
            outcome = JobOutcome(
                job,
                "accepted",
                facility_id,
                candidate.latency_ms,
                candidate.completion_min,
                resources,
            )
            heapq.heappush(
                self._heaps[facility_id],
                (candidate.completion_min, job.id, job.slots_required),
            )
            self._occupied[facility_id] += job.slots_required
        self._outcomes[job.id] = outcome
        self._index += 1
        return outcome

    def job_status(self, job_id: str) -> str:
        job = self._jobs.get(job_id)
        if job is None:
            raise ValueError("Unknown job ID")
        outcome = self._outcomes.get(job_id)
        if outcome is None:
            return "not_arrived" if job.arrival_min > self._clock else "pending"
        if outcome.status == "rejected":
            return "rejected"
        return "completed" if outcome.completion_min <= self._clock else "running"

    def finish(self) -> tuple[JobOutcome, ...]:
        """Drain completion events after every arrival has a decision; no horizon truncation."""
        if self.next_job is not None:
            raise ValueError("Cannot finish while arrivals remain undecided")
        final = max(
            (item[0] for heap in self._heaps.values() for item in heap),
            default=self._clock,
        )
        self._advance(final)
        return self.outcomes
