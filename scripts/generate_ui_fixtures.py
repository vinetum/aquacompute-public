"""Capture real API outputs for frontend adversarial-state tests; never runtime data.

Run with the backend dev venv. Inputs are explicitly invented arithmetic fixtures,
not benchmarks. No scientific equations or results are implemented in this script.
"""

import json
import sys
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app.main import create_app  # noqa: E402
from app.simulation.models import Facility, Job, Location, Scenario  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402


def fixture(kind):
    a = Facility("a", "Invented region A", Location(0, 0), 1, 1, 1, 0, 0.3, 0.1)
    b = replace(
        a,
        id="b",
        region_label="Invented region B",
        location=Location(0, 10),
        wue_l_per_kwh_it=2,
    )
    first = Job("j1", b.location, 0, 10, 30, 1, 1, 1000)
    second = replace(
        first,
        id="j2",
        origin=a.location,
        arrival_min=1,
        duration_min=1,
        energy_it_kwh=100,
        eligible_facility_ids=("a",) if kind in ("unequal", "different_ids") else None,
    )
    jobs = (first, second)
    if kind == "different_ids":
        jobs += (
            replace(
                first,
                id="j3",
                arrival_min=2,
                duration_min=1,
                eligible_facility_ids=("b",),
            ),
        )
    if kind == "equal":
        b = replace(b, wue_l_per_kwh_it=1)
    elif kind == "zero":
        a, b = (replace(site, wue_l_per_kwh_it=0) for site in (a, b))
    elif kind == "rejected":
        jobs = ()
    elif kind == "hand":
        a = replace(a, pue=1.5, wue_l_per_kwh_it=0.4, grid_water_l_per_kwh_facility=0.2)
        b = replace(a, id="b", region_label="Invented region B")
        jobs = (replace(first, energy_it_kwh=2),)
    padding = tuple(
        replace(
            first,
            id=f"rejected-{i:03}",
            arrival_min=40,
            deadline_min=60,
            eligible_facility_ids=(),
        )
        for i in range(50 - len(jobs))
    )
    return Scenario(
        "typical",
        42,
        (a, b),
        jobs + padding,
        ("Invented adversarial UI test fixture; not measured facilities.",),
    )


if __name__ == "__main__":
    destination = ROOT / "frontend/src/__tests__/fixtures"
    destination.mkdir(parents=True, exist_ok=True)
    with TestClient(create_app()) as api:
        for name, path in [("metadata", "/api/metadata"), ("health", "/api/health")]:
            (destination / (name + ".json")).write_text(
                json.dumps(api.get(path).json(), separators=(",", ":")) + "\n"
            )
        for kind in (
            "hand",
            "negative",
            "unequal",
            "different_ids",
            "equal",
            "zero",
            "rejected",
        ):
            with patch("app.service.generate_scenario", return_value=fixture(kind)):
                response = api.post(
                    "/api/compare",
                    json={
                        "job_count": 50,
                        "decision_limit": 2,
                        "algorithms": ["local_first", "water_aware", "multi_objective"],
                        "objective_weights": {
                            "water": 1,
                            "carbon": 1,
                            "cost": 1,
                            "latency": 1,
                        },
                    },
                )
            assert response.status_code == 200, response.text
            data = response.json()
            (destination / (kind + ".json")).write_text(
                json.dumps(data, separators=(",", ":")) + "\n"
            )
    print(
        "Captured health, metadata and seven real scientific API test fixtures (capture timing is observational only)."
    )
