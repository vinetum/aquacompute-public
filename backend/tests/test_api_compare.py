import math
from dataclasses import replace

import pytest
from app.main import create_app
from app.schemas import CompareResponse
from app.simulation.compare import compare_scenario
from app.simulation.models import Location, Scenario
from fastapi.testclient import TestClient


@pytest.fixture
def api():
    with TestClient(create_app(), raise_server_exceptions=False) as client:
        yield client


def test_metadata_and_documented_defaults(api):
    metadata = api.get("/api/metadata")
    assert metadata.status_code == 200
    data = metadata.json()
    assert data["limits"]["job_count_max"] == 2000
    assert data["limits"]["request_bytes_max"] == 16384
    assert data["defaults"]["algorithms"] == ["local_first", "water_aware"]
    assert len(data["scenarios"]) == 4 and len(data["algorithms"]) == 3
    response = api.post("/api/compare", json={})
    assert response.status_code == 200
    assert response.json()["job_count"] == 300


@pytest.mark.parametrize("scenario", ["typical", "heatwave", "scarcity", "capacity"])
def test_deterministic_replay_schema_and_reconciliation(api, scenario):
    request = {"seed": 42, "job_count": 50, "scenario": scenario, "decision_limit": 3}
    left, right = [api.post("/api/compare", json=request) for _ in range(2)]
    assert left.status_code == right.status_code == 200
    a, b = left.json(), right.json()
    CompareResponse.model_validate_json(left.content)
    a.pop("timing")
    b.pop("timing")
    assert a == b
    assert a["multi_objective"] is a["multi_objective_comparison"] is None
    assert a["synthetic"] and len(a["facilities"]) == 8 and len(a["jobs"]) == 50
    for key in ["baseline", "water_aware"]:
        run = a[key]
        assert run["scenario_hash"] == a["scenario_hash"]
        assert len(run["outcomes"]) == 50 and len(run["decisions"]) == 3
        assert run["decisions_truncated"] and run["decisions_returned"] == 3
        summary = run["summary"]
        assert summary["jobs_completed"] == summary["jobs_accepted"]
        assert summary["deadline_missed_jobs"] == 0
        for field, total in summary["resources"].items():
            assert math.fsum(
                row["resources"][field] for row in run["outcomes"]
            ) == pytest.approx(total)
            assert math.fsum(
                row["resources"][field] for row in run["by_facility"]
            ) == pytest.approx(total)
    assert (
        a["export"]["complete_policy_outcomes"] and a["export"]["complete_job_inputs"]
    )


def test_optional_multi_objective_order_and_weights_are_reproducible(api):
    request = {
        "seed": 0,
        "job_count": 50,
        "algorithms": ["multi_objective", "water_aware", "local_first"],
        "objective_weights": {"water": 0, "carbon": 1, "cost": 0, "latency": 0},
        "decision_limit": 0,
    }
    response = api.post("/api/compare", json=request)
    assert response.status_code == 200
    data = response.json()
    assert data["algorithms"] == ["local_first", "water_aware", "multi_objective"]
    assert data["multi_objective"]["normalized_weights"] == [0, 1, 0, 0]
    assert data["multi_objective_comparison"]["candidate_policy"] == "multi_objective"
    assert data["multi_objective"]["decisions"] == []
    reverse = api.post(
        "/api/compare",
        json={**request, "algorithms": list(reversed(request["algorithms"]))},
    ).json()
    data.pop("timing")
    reverse.pop("timing")
    assert data == reverse


def test_returned_raw_parameters_replay_weighted_experiment_exactly(api):
    request = {
        "job_count": 50,
        "algorithms": ["multi_objective", "water_aware", "local_first"],
        "objective_weights": {"water": 1, "carbon": 2, "cost": 3, "latency": 4},
        "decision_limit": 1,
    }
    a = api.post("/api/compare", json=request).json()
    b = api.post("/api/compare", json=a["parameters"]).json()
    assert a["parameters"]["objective_weights"] == {
        "water": 1,
        "carbon": 2,
        "cost": 3,
        "latency": 4,
    }
    a.pop("timing")
    b.pop("timing")
    assert a == b


@pytest.mark.parametrize(
    "changes",
    [
        {"seed": True},
        {"seed": "42"},
        {"seed": 42.0},
        {"seed": -1},
        {"seed": 2**32},
        {"job_count": 49},
        {"job_count": 2001},
        {"job_count": True},
        {"job_count": 50.0},
        {"scenario": "arbitrary"},
        {"scenario": None},
        {"algorithms": ["water_aware"]},
        {"algorithms": ["local_first", "unknown"]},
        {"algorithms": ["local_first", "water_aware", "water_aware"]},
        {"objective_weights": {"water": 1}},
        {
            "algorithms": ["local_first", "water_aware", "multi_objective"],
            "objective_weights": {"water": 0, "carbon": 0, "cost": 0, "latency": 0},
        },
        {
            "algorithms": ["local_first", "water_aware", "multi_objective"],
            "objective_weights": {"carbon": -1},
        },
        {
            "algorithms": ["local_first", "water_aware", "multi_objective"],
            "objective_weights": {"water": True},
        },
        {
            "algorithms": ["local_first", "water_aware", "multi_objective"],
            "objective_weights": {"water": "1"},
        },
        {
            "algorithms": ["local_first", "water_aware", "multi_objective"],
            "objective_weights": {"unknown": 1},
        },
        {"decision_limit": 51},
        {"decision_limit": -1},
        {"decision_limit": False},
        {"jobs": []},
        {"facilities": []},
    ],
)
def test_invalid_requests_fail_before_generation(api, monkeypatch, changes):
    def forbidden(*args):
        pytest.fail("Invalid request reached scientific generation")

    monkeypatch.setattr("app.service.generate_scenario", forbidden)
    response = api.post("/api/compare", json={"job_count": 50, **changes})
    assert response.status_code == 422
    assert response.json()["error"]["message"]
    assert len(response.json()["error"].get("details", [])) <= 8


@pytest.mark.parametrize(
    "raw",
    [
        b'{"seed":NaN}',
        b'{"seed":Infinity}',
        b'{"seed":-Infinity}',
        b'{"seed":1,"seed":2}',
        b'{"job_count":',
        b"[]",
        b"null",
        b"\xff",
        b'{"objective_weights":{"water":1e999},"algorithms":["local_first","water_aware","multi_objective"]}',
    ],
)
def test_invalid_json_and_nonfinite_values(api, raw):
    response = api.post(
        "/api/compare", content=raw, headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 422
    assert "traceback" not in response.text.lower()


def padded_scenario(site, job, kind):
    a = replace(
        site,
        id="a",
        location=Location(0, 0),
        pue=1,
        capacity_slots=1,
        wue_l_per_kwh_it=1,
        grid_water_l_per_kwh_facility=0,
    )
    b = replace(a, id="b", location=Location(0, 10), wue_l_per_kwh_it=2)
    first = replace(
        job,
        id="j1",
        origin=b.location,
        energy_it_kwh=1,
        duration_min=10,
        deadline_min=30,
    )
    second = replace(
        job,
        id="j2",
        arrival_min=1,
        deadline_min=30,
        energy_it_kwh=100,
        eligible_facility_ids=("a",) if kind == "unequal" else None,
    )
    jobs = (first, second)
    if kind == "hand":
        a = replace(
            a,
            pue=1.5,
            wue_l_per_kwh_it=0.4,
            grid_water_l_per_kwh_facility=0.2,
            carbon_kg_per_kwh_facility=0.3,
            usd_per_kwh_facility=0.1,
        )
        b = replace(a, id="b")
        jobs = (replace(job, id="j1"),)
    elif kind == "equal":
        b = replace(a, id="b", location=Location(0, 10))
    elif kind == "zero":
        a, b = (
            replace(s, wue_l_per_kwh_it=0, grid_water_l_per_kwh_facility=0)
            for s in (a, b)
        )
    elif kind == "rejected":
        jobs = ()
    rejected = tuple(
        replace(
            job,
            id=f"rejected-{i:03d}",
            arrival_min=40,
            deadline_min=50,
            eligible_facility_ids=(),
        )
        for i in range(50 - len(jobs))
    )
    return Scenario(
        "typical", 42, (a, b), jobs + rejected, ("invented_adversarial_test_fixture",)
    )


@pytest.mark.parametrize(
    "kind", ["hand", "negative", "unequal", "equal", "zero", "rejected"]
)
def test_adversarial_science_through_http_equals_library(
    api, monkeypatch, site, job, kind
):
    scenario = padded_scenario(site, job, kind)
    calls = []

    def generate(*args):
        calls.append(args)
        return scenario

    monkeypatch.setattr("app.service.generate_scenario", generate)
    response = api.post(
        "/api/compare",
        json={
            "job_count": 50,
            "algorithms": ["local_first", "water_aware", "multi_objective"],
        },
    )
    assert response.status_code == 200
    assert len(calls) == 1
    data = response.json()
    report = compare_scenario(scenario)
    assert data["experiment_hash"] == report.experiment_hash
    assert (
        data["comparison"]["matched_job_totals"]["baseline"]["total_water_l"]
        == report.comparisons[0].matched_baseline_resources.total_water_l
    )
    assert (
        data["comparison"]["matched_job_totals"]["candidate"]["total_water_l"]
        == report.comparisons[0].matched_candidate_resources.total_water_l
    )
    for name, run in zip(["baseline", "water_aware", "multi_objective"], report.runs):
        assert (
            data[name]["summary"]["resources"]["total_water_l"]
            == run.totals.resources.total_water_l
        )
        assert (
            data[name]["summary"]["resources"]["carbon_kg_co2e"]
            == run.totals.resources.carbon_kg_co2e
        )
        assert data[name]["summary"]["jobs_completed"] == run.jobs_completed
    pair = data["comparison"]
    if kind == "hand":
        metrics = data["baseline"]["summary"]["resources"]
        assert metrics == pytest.approx(
            {
                "it_energy_kwh": 2,
                "facility_energy_kwh": 3,
                "direct_water_l": 0.8,
                "indirect_water_l": 0.6,
                "total_water_l": 1.4,
                "carbon_kg_co2e": 0.9,
                "electricity_cost_usd": 0.3,
            }
        )
    elif kind == "negative":
        assert pair["service_parity"] and pair["water_difference_l"] == -99
        assert pair["headline_total_water_change_pct"] == pytest.approx(-99 / 102 * 100)
    elif kind == "unequal":
        assert not pair["service_parity"]
        assert (
            pair["headline_total_water_change_pct"]
            is pair["water_difference_l"]
            is None
        )
        assert (
            pair["shared_job_ids"] == ["j1"] and pair["matched_water_change_pct"] == 50
        )
        assert pair["matched_basis"] == "shared completed jobs only"
    elif kind == "equal":
        assert pair["headline_total_water_change_pct"] == 0
    elif kind in {"zero", "rejected"}:
        assert pair["headline_total_water_change_pct"] is None


def test_internal_failures_are_sanitized_and_gate_recovers(api, monkeypatch):
    from app import service

    original = service.generate_scenario

    def broken(*args):
        raise RuntimeError("private sentinel")

    monkeypatch.setattr(service, "generate_scenario", broken)
    response = api.post("/api/compare", json={"job_count": 50})
    assert response.status_code == 500
    assert response.json() == {
        "error": {"code": "internal_error", "message": "Unexpected server error"}
    }
    assert "private sentinel" not in response.text
    monkeypatch.setattr(service, "generate_scenario", original)
    assert api.post("/api/compare", json={"job_count": 50}).status_code == 200


def test_openapi_schemas_match_response_and_no_arbitrary_arrays(api):
    schema = api.get("/api/openapi.json").json()
    assert set(schema["paths"]) == {"/api/health", "/api/metadata", "/api/compare"}
    request = schema["components"]["schemas"]["CompareRequest"]
    assert request["additionalProperties"] is False
    assert request["properties"]["job_count"]["maximum"] == 2000
    assert request["properties"]["decision_limit"]["maximum"] == 50
    ref = schema["paths"]["/api/compare"]["post"]["responses"]["200"]["content"][
        "application/json"
    ]["schema"]["$ref"]
    assert ref.endswith("/CompareResponse")
    assert api.get("/api/compare").status_code == 405
    assert api.post("/api/health").status_code == 405


def test_maximum_jobs_all_policies_complete_output_below_cap(api):
    response = api.post(
        "/api/compare",
        json={
            "seed": 2**32 - 1,
            "job_count": 2000,
            "scenario": "capacity",
            "algorithms": ["local_first", "water_aware", "multi_objective"],
            "decision_limit": 50,
        },
    )
    assert response.status_code == 200
    assert len(response.content) <= 4 * 1024 * 1024
    data = response.json()
    assert len(data["jobs"]) == 2000
    for key in ["baseline", "water_aware", "multi_objective"]:
        assert len(data[key]["outcomes"]) == 2000 and len(data[key]["decisions"]) == 50


def test_openapi_snapshot_and_example_are_current(api):
    import subprocess
    import sys
    from pathlib import Path

    subprocess.run([sys.executable, "scripts/export_openapi.py", "--check"], check=True)
    path = Path("docs/examples/compare-response.json")
    CompareResponse.model_validate_json(path.read_bytes())
