"""HTTP orchestration proof: one frozen input and fresh policy engines per request."""

import pytest
from app import service
from app.main import create_app
from app.simulation import policies
from fastapi.testclient import TestClient


@pytest.mark.parametrize("preset", ["typical", "heatwave", "scarcity", "capacity"])
def test_http_replay_shares_immutable_inputs_and_isolates_engines(monkeypatch, preset):
    generated = []
    engines = []
    original_generate = service.generate_scenario
    original_engine = policies.CapacityEngine

    def capture_scenario(*args):
        scenario = original_generate(*args)
        generated.append((scenario, scenario.canonical_json()))
        return scenario

    def capture_engine(scenario):
        engine = original_engine(scenario)
        assert engine.outcomes == () and engine.clock_min == 0
        engines.append(engine)
        return engine

    monkeypatch.setattr(service, "generate_scenario", capture_scenario)
    monkeypatch.setattr(policies, "CapacityEngine", capture_engine)
    body = {
        "seed": 42,
        "job_count": 50,
        "scenario": preset,
        "algorithms": ["local_first", "water_aware", "multi_objective"],
        "objective_weights": {"water": 2, "carbon": 1, "cost": 0, "latency": 3},
    }
    with TestClient(create_app()) as client:
        responses = [client.post("/api/compare", json=body) for _ in range(2)]
    assert all(response.status_code == 200 for response in responses)
    left, right = [response.json() for response in responses]
    left.pop("timing")
    right.pop("timing")
    assert left == right
    assert len(generated) == 2 and len(engines) == 6
    assert len({id(engine) for engine in engines}) == 6
    for index, (scenario, canonical) in enumerate(generated):
        assert scenario.canonical_json() == canonical
        group = engines[index * 3 : (index + 1) * 3]
        assert all(engine.scenario is scenario for engine in group)
        assert all(len(engine.outcomes) == 50 for engine in group)
        assert all(
            tuple(row.job for row in engine.outcomes) == scenario.jobs
            for engine in group
        )
