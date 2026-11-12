"""Local-RNG, versioned synthetic workload construction, independent of policies."""

from random import Random

from .fixtures import BASE_ASSUMPTIONS, PRESET_ASSUMPTIONS, facilities_for
from .models import MAX_SEED, Job, Location, Scenario, integer


def generate_scenario(
    seed: int = 42, job_count: int = 300, scenario: str = "typical"
) -> Scenario:
    integer(seed, "seed", 0, MAX_SEED)
    integer(job_count, "job_count", 50, 2000)
    sites = facilities_for(scenario)
    rng = Random(seed)
    jobs = []
    for index in range(job_count):
        origin = rng.choice(sites).location
        location = Location(
            origin.latitude + rng.uniform(-0.5, 0.5),
            origin.longitude + rng.uniform(-0.5, 0.5),
        )
        arrival = round(rng.uniform(0, 120), 6)
        profile = rng.random()
        if profile < 0.65:
            duration, slots = rng.uniform(1, 5), rng.choice((1, 2))
        elif profile < 0.95:
            duration, slots = rng.uniform(5, 30), rng.choice((2, 4))
        else:
            duration, slots = rng.uniform(30, 90), rng.choice((4, 8))
        duration = round(duration, 6)
        energy = duration / 60 * slots * rng.uniform(0.2, 0.8)
        slack = (
            rng.uniform(0.00005, 0.001) if rng.random() < 0.1 else rng.uniform(0.1, 15)
        )
        jobs.append(
            Job(
                id=f"job-{index:06d}",
                origin=location,
                arrival_min=arrival,
                duration_min=duration,
                deadline_min=arrival + duration + slack,
                energy_it_kwh=energy,
                slots_required=slots,
                max_network_latency_ms=rng.choice((20, 50, 100, 150)),
            )
        )
    return Scenario(
        scenario,
        seed,
        sites,
        tuple(jobs),
        BASE_ASSUMPTIONS + (PRESET_ASSUMPTIONS[scenario],),
    )
