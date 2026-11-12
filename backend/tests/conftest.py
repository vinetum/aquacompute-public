import pytest
from app.simulation.models import Facility, Job, Location


@pytest.fixture
def site():
    return Facility(
        "site", "Invented test region", Location(0, 0), 2, 1.5, 0.4, 0.2, 0.3, 0.1
    )


@pytest.fixture
def job():
    return Job("j1", Location(0, 0), 0, 1, 10, 2, 1, 1000)
