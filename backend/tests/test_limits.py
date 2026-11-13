import asyncio
import threading
from dataclasses import replace

import httpx
import pytest
from app import service
from app.limits import ApiLimits, ComputeBudgetExceeded
from app.main import create_app
from fastapi.testclient import TestClient


def test_oversized_declared_and_streamed_requests_never_generate(monkeypatch):
    def forbidden(*args):
        pytest.fail("Oversized input reached generation")

    monkeypatch.setattr(service, "generate_scenario", forbidden)
    with TestClient(create_app()) as client:
        response = client.post(
            "/api/compare",
            content=b"{}",
            headers={"Content-Type": "application/json", "Content-Length": "16385"},
        )
        assert response.status_code == 413

    async def check():
        async def chunks():
            for _ in range(20):
                yield b" " * 1024

        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=create_app()), base_url="http://test"
        ) as client:
            response = await client.post(
                "/api/compare",
                content=chunks(),
                headers={"Content-Type": "application/json"},
            )
            assert response.status_code == 413

    asyncio.run(check())


@pytest.mark.parametrize(
    "headers,code",
    [
        ({"Content-Type": "text/plain"}, 415),
        ({"Content-Type": "application/json", "Content-Encoding": "gzip"}, 415),
        ({"Content-Type": "application/json", "Content-Length": "-1"}, 400),
        ({"Content-Type": "application/json", "Content-Length": "1"}, 400),
    ],
)
def test_representation_and_length_errors(headers, code):
    with TestClient(create_app()) as client:
        assert (
            client.post("/api/compare", content=b"{}", headers=headers).status_code
            == code
        )


def test_body_read_timeout():
    async def check():
        async def slow():
            await asyncio.sleep(0.05)
            yield b"{}"

        app = create_app(limits=replace(ApiLimits(), body_seconds=0.01))
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client:
            response = await client.post(
                "/api/compare",
                content=slow(),
                headers={"Content-Type": "application/json"},
            )
            assert response.status_code == 408

    asyncio.run(check())


def test_response_and_compute_limits_release_permit(monkeypatch):
    app = create_app(limits=replace(ApiLimits(), response_bytes=1024))
    with TestClient(app) as client:
        for _ in range(2):
            response = client.post("/api/compare", json={"job_count": 50})
            assert (
                response.status_code == 503
                and response.json()["error"]["code"] == "response_too_large"
            )
    original = service.run_policy
    calls = []

    def expired(*args, checkpoint=None):
        assert checkpoint is not None
        calls.append(checkpoint)
        raise ComputeBudgetExceeded()

    monkeypatch.setattr(service, "run_policy", expired)
    app = create_app()
    with TestClient(app) as client:
        response = client.post("/api/compare", json={"job_count": 50})
        assert (
            response.status_code == 503
            and response.json()["error"]["code"] == "compute_budget_exceeded"
        )
        assert len(calls) == 1
        monkeypatch.setattr(service, "run_policy", original)
        assert client.post("/api/compare", json={"job_count": 50}).status_code == 200


def test_actual_cooperative_timeout_and_next_request(monkeypatch):
    original = service.generate_scenario

    def slow(*args):
        import time

        time.sleep(0.02)
        return original(*args)

    monkeypatch.setattr(service, "generate_scenario", slow)
    app = create_app(limits=replace(ApiLimits(), compute_seconds=0.01))
    with TestClient(app) as client:
        response = client.post("/api/compare", json={"job_count": 50})
        assert response.status_code == 503
        assert response.json()["error"]["code"] == "compute_budget_exceeded"
        assert not app.state.comparison_gate.locked()


def test_busy_health_responsive_cancellation_and_eventual_cleanup(monkeypatch):
    entered, release = threading.Event(), threading.Event()
    original = service.execute_comparison

    def blocked(*args):
        entered.set()
        assert release.wait(3)
        return original(*args)

    monkeypatch.setattr(service, "execute_comparison", blocked)

    async def check():
        app = create_app()
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client:
            first = asyncio.create_task(
                client.post("/api/compare", json={"job_count": 50})
            )
            try:
                assert await asyncio.to_thread(entered.wait, 2)
                assert (await client.get("/api/health")).status_code == 200
                assert (await client.get("/api/metadata")).status_code == 200
                busy = await client.post("/api/compare", json={"job_count": 50})
                assert busy.status_code == 429 and busy.headers["Retry-After"] == "1"
                first.cancel()
                with pytest.raises(asyncio.CancelledError):
                    await first
                assert app.state.comparison_gate.locked()
                assert (
                    await client.post("/api/compare", json={"job_count": 50})
                ).status_code == 429
            finally:
                release.set()
                task = app.state.active_comparison
                if task is not None:
                    await task
            assert not app.state.comparison_gate.locked()
            assert (
                await client.post("/api/compare", json={"job_count": 50})
            ).status_code == 200

    asyncio.run(check())


def test_configured_maximum_and_budget_validation():
    app = create_app(limits=replace(ApiLimits(), max_jobs=50))
    with TestClient(app) as client:
        assert client.get("/api/metadata").json()["limits"]["job_count_max"] == 50
        assert client.post("/api/compare", json={"job_count": 51}).status_code == 422
        assert client.post("/api/compare", json={"job_count": 50}).status_code == 200
        implicit = client.post("/api/compare", json={})
        assert implicit.status_code == 200 and implicit.json()["job_count"] == 50
    for changes in [
        {"max_jobs": 2001},
        {"response_bytes": 4194305},
        {"request_bytes": 16385},
        {"compute_seconds": float("inf")},
        {"compute_seconds": 0},
        {"body_seconds": True},
    ]:
        with pytest.raises(ValueError):
            replace(ApiLimits(), **changes)


def test_checkpoint_preserves_science_and_can_stop_between_jobs():
    from app.simulation.generator import generate_scenario
    from app.simulation.policies import run_policy

    scenario = generate_scenario(42, 50)
    original = scenario.scenario_hash
    checks = []
    guarded = run_policy(scenario, "water_aware", checkpoint=lambda: checks.append(1))
    assert guarded == run_policy(scenario, "water_aware")
    assert len(checks) >= len(scenario.jobs)

    def interrupted():
        raise ComputeBudgetExceeded()

    with pytest.raises(ComputeBudgetExceeded):
        run_policy(scenario, "water_aware", checkpoint=interrupted)
    assert scenario.scenario_hash == original
