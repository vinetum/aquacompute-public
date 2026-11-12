import json
import os
import random
import subprocess
import sys
from dataclasses import replace

import pytest
from app.simulation.engine import CapacityEngine
from app.simulation.generator import generate_scenario
from app.simulation.models import Scenario


@pytest.mark.parametrize("name", ["typical", "heatwave", "scarcity", "capacity"])
def test_repeated_seed_serialization_and_upper_job_bound(name):
    first = generate_scenario(2**32 - 1, 2000, name)
    second = generate_scenario(2**32 - 1, 2000, name)
    assert first == second
    assert first.canonical_json() == second.canonical_json()
    assert first.scenario_hash == second.scenario_hash
    assert len(first.jobs) == len({j.id for j in first.jobs}) == 2000
    assert list(first.jobs) == sorted(first.jobs, key=lambda j: (j.arrival_min, j.id))
    for job in first.jobs:
        assert 0 <= job.arrival_min <= 120
        assert 1 <= job.duration_min <= 90
        assert job.slots_required in {1, 2, 4, 8}
        power = job.energy_it_kwh * 60 / job.duration_min / job.slots_required
        assert 0.2 <= power <= 0.8
        assert job.deadline_min > job.arrival_min + job.duration_min
        assert job.data_provenance == "synthetic_illustrative"


def test_rng_is_local_and_multiple_seeds_change_inputs():
    random.seed(17)
    before = random.getstate()
    snapshots = [generate_scenario(seed, 50) for seed in range(5)]
    assert random.getstate() == before
    assert len({x.scenario_hash for x in snapshots}) == 5
    assert len({x.jobs[0] for x in snapshots}) == 5


def test_hash_is_stable_across_python_hash_seeds():
    code = "from app.simulation.generator import generate_scenario; print(generate_scenario(42,50).scenario_hash)"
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


def test_canonical_identity_covers_assumptions_and_all_inputs():
    original = generate_scenario(42, 50)
    assert json.loads(original.canonical_json())["seed"] == 42
    assert (
        replace(
            original, jobs=original.jobs[::-1], facilities=original.facilities[::-1]
        ).scenario_hash
        == original.scenario_hash
    )
    for changed in [
        replace(original, scenario_version="different"),
        replace(original, assumptions=("different",)),
        replace(
            original,
            facilities=(replace(original.facilities[0], pue=2),)
            + original.facilities[1:],
        ),
        replace(
            original,
            jobs=(replace(original.jobs[0], energy_it_kwh=3),) + original.jobs[1:],
        ),
    ]:
        assert changed.scenario_hash != original.scenario_hash


def test_two_engine_states_do_not_mutate_shared_snapshot(site, job):
    scenario = Scenario("custom", 42, (site,), (job,))
    before = scenario.canonical_json()
    first, second = CapacityEngine(scenario), CapacityEngine(scenario)
    first.decide(site.id)
    assert first.available_slots(site.id) == 1
    assert second.available_slots(site.id) == 2
    assert second.outcomes == ()
    assert second.decide(site.id) == first.outcomes[0]
    first.finish()
    second.finish()
    assert scenario.canonical_json() == before
    with pytest.raises(AttributeError):
        first.scenario = scenario


@pytest.mark.parametrize(
    "changes",
    [
        {"seed": -1},
        {"seed": 2**32},
        {"seed": True},
        {"seed": 1.0},
        {"seed": "42"},
        {"job_count": 49},
        {"job_count": 2001},
        {"job_count": False},
        {"job_count": 50.0},
    ],
)
def test_generator_strict_public_input_bounds(changes):
    with pytest.raises(ValueError):
        generate_scenario(**changes)
