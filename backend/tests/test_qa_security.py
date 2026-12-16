"""Stage 07 adversarial transport/static cases; only invented sentinel data."""

import json

import pytest
from app.config import Settings
from app.main import create_app
from fastapi.testclient import TestClient


@pytest.fixture
def static_root(tmp_path):
    root = tmp_path / "static"
    root.mkdir()
    (root / "index.html").write_text("<!doctype html><title>QA fixture</title>")
    (root / "assets").mkdir()
    (root / "assets" / "app.js").write_text("void 0;")
    return root


@pytest.mark.parametrize(
    "path", ["/%00", "/assets/%00", "/" + "x" * 300, "/assets/" + "x" * 300]
)
def test_unrepresentable_static_paths_are_json_404_and_recover(static_root, path):
    with TestClient(
        create_app(Settings(static_dir=static_root)), raise_server_exceptions=False
    ) as client:
        response = client.get(path)
        assert response.status_code == 404
        assert response.json()["error"]["code"] == "http_404"
        assert (
            "Traceback" not in response.text and str(static_root) not in response.text
        )
        assert client.get("/api/health").status_code == 200
        assert client.get("/experiment/replay").status_code == 200


def test_spa_index_symlink_cannot_escape_static_root(static_root):
    outside = static_root.parent / "outside.txt"
    outside.write_text("INVENTED_PRIVATE_SENTINEL")
    (static_root / "index.html").unlink()
    (static_root / "index.html").symlink_to(outside)
    with TestClient(
        create_app(Settings(static_dir=static_root)), raise_server_exceptions=False
    ) as client:
        response = client.get("/nested/experiment")
        assert response.status_code == 404
        assert "INVENTED_PRIVATE_SENTINEL" not in response.text


def test_static_symlink_loop_is_404_not_server_failure(static_root):
    (static_root / "loop").symlink_to(static_root / "loop")
    with TestClient(
        create_app(Settings(static_dir=static_root)), raise_server_exceptions=False
    ) as client:
        assert client.get("/loop").status_code == 404


@pytest.mark.parametrize(
    "body",
    [
        b'{"\\ud800":1}',
        b'{"objective_weights":{"\\udfff":1}}',
        b'{"seed":1e999}',
        b'{"seed":-1e999}',
        b'{"seed":true}',
        b'{"seed":4294967296}',
        b'{"seed":-1}',
        b'{"seed":42.0}',
        b'{"job_count":50,"job_count":51}',
        b'{"job_count":"50"}',
        b'{"algorithms":["local_first","water_aware","water_aware"]}',
        b'{"algorithms":["local_first","water_aware","multi_objective"],"objective_weights":{"water":1e999}}',
        b'{"__proto__":{"polluted":true}}',
        b"[" * 1500 + b"]" * 1500,
        b'{"seed":NaN}',
        b"\xff",
        b"null",
        b"[]",
    ],
)
def test_malformed_and_extreme_requests_reject_without_poisoning_service(body):
    app = create_app()
    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.post(
            "/api/compare", content=body, headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422
        assert len(response.content) < 2048
        error = response.json()["error"]
        assert len(error.get("details", [])) <= 8
        assert "Traceback" not in response.text and "__file__" not in response.text
        assert not app.state.comparison_gate.locked()
        assert client.get("/api/health").status_code == 200


@pytest.mark.parametrize("seed", [0, 4294967295])
def test_extreme_valid_seed_and_finite_weight_replay(seed):
    body = {
        "seed": seed,
        "job_count": 50,
        "decision_limit": 0,
        "algorithms": ["multi_objective", "water_aware", "local_first"],
        "objective_weights": {
            "water": 1e308,
            "carbon": 5e-324,
            "cost": 0,
            "latency": 1e308,
        },
    }
    with TestClient(create_app()) as client:
        left, right = [client.post("/api/compare", json=body) for _ in range(2)]
    assert left.status_code == right.status_code == 200
    a, b = left.json(), right.json()
    a.pop("timing")
    b.pop("timing")
    assert a == b
    assert a["multi_objective"]["normalized_weights"] == [0.5, 0, 0, 0.5]
    assert len(a["jobs"]) == 50 and a["baseline"]["decisions"] == []
    json.dumps(a, allow_nan=False)
