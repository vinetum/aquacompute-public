"""Test-only API with invented scientific counterexamples; never a production app.

Uses the unchanged routes/engine. Reserved seeds work only in this separate
process. Production keeps the real seeded generator and no extra endpoints.
"""

import sys
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "scripts"))

from app import service  # noqa: E402
from app.main import create_app  # noqa: E402
from generate_ui_fixtures import fixture  # noqa: E402

_original = service.generate_scenario
_cases = {
    1001: "negative",
    1002: "equal",
    1003: "unequal",
    1004: "different_ids",
    1005: "zero",
    1006: "rejected",
}
_failed_once = False


def test_scenario(seed, job_count, scenario):
    global _failed_once
    if job_count == 50 and scenario == "typical":
        if seed == 1099 and not _failed_once:
            _failed_once = True
            raise RuntimeError("invented test-only internal failure sentinel")
        if seed in _cases:
            return replace(fixture(_cases[seed]), seed=seed)
    return _original(seed, job_count, scenario)


service.generate_scenario = test_scenario
app = create_app()
