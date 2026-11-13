from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


@pytest.fixture
def built_frontend(tmp_path: Path) -> Path:
    (tmp_path / "index.html").write_text(
        "<!doctype html><title>AquaCompute test shell</title>"
    )
    (tmp_path / "assets").mkdir()
    (tmp_path / "assets" / "app.js").write_text("console.log('fixture');")
    return tmp_path


def test_health_without_frontend_or_running_simulation(tmp_path):
    with TestClient(create_app(Settings(static_dir=tmp_path))) as client:
        response = client.get("/api/health")
        assert response.status_code == 200
        assert response.json() == {
            "status": "ok",
            "service": "aquacompute",
            "model_version": "v1",
            "stage": "api",
            "simulation_available": True,
        }
        assert client.get("/").status_code == 503
        assert "/api/health" in client.get("/api/openapi.json").json()["paths"]
        assert "/{path}" not in client.get("/api/openapi.json").json()["paths"]


@pytest.mark.parametrize(
    "method,path", [("GET", "/api"), ("GET", "/api/missing"), ("POST", "/api/missing")]
)
def test_unknown_api_never_returns_spa(built_frontend, method, path):
    with TestClient(create_app(Settings(static_dir=built_frontend))) as client:
        response = client.request(method, path)
        assert response.status_code == 404
        assert response.headers["content-type"].startswith("application/json")
        assert response.json()["error"]["code"] == "http_404"


def test_production_static_and_spa_paths(built_frontend):
    with TestClient(
        create_app(Settings(app_env="production", static_dir=built_frontend))
    ) as client:
        assert "AquaCompute test shell" in client.get("/").text
        assert "AquaCompute test shell" in client.get("/methodology").text
        asset = client.get("/assets/app.js")
        assert asset.status_code == 200
        assert "javascript" in asset.headers["content-type"]
        assert client.head("/assets/app.js").content == b""
        assert client.get("/assets/missing.js").status_code == 404
        assert client.get("/missing.css").status_code == 404
        assert client.post("/").status_code == 405


def test_static_traversal_and_symlink_escape_are_denied(built_frontend, tmp_path):
    secret = tmp_path.parent / f"{tmp_path.name}-private.txt"
    secret.write_text("private sentinel")
    (built_frontend / "escape.txt").symlink_to(secret)
    with TestClient(create_app(Settings(static_dir=built_frontend))) as client:
        assert client.get("/escape.txt").status_code == 404
        assert client.get("/assets/%2e%2e/%2e%2e/private.txt").status_code == 404
    secret.unlink()


def test_production_fails_fast_without_built_assets(tmp_path):
    with pytest.raises(RuntimeError, match="Production frontend missing"):
        with TestClient(
            create_app(Settings(app_env="production", static_dir=tmp_path))
        ):
            pass


def test_error_is_sanitized(built_frontend):
    app = create_app(Settings(static_dir=built_frontend))

    @app.get("/api/test-error")
    async def broken():
        raise RuntimeError("private sentinel")

    # This route must precede the catch-all for this test-only endpoint.
    app.router.routes.insert(-1, app.router.routes.pop())
    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.get("/api/test-error")
        assert response.status_code == 500
        assert response.json() == {
            "error": {"code": "internal_error", "message": "Unexpected server error"}
        }
        assert "private sentinel" not in response.text
