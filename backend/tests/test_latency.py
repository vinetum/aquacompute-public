import math

import pytest
from app.simulation.latency import EARTH_RADIUS_KM, great_circle_km, network_latency_ms
from app.simulation.models import Location


def test_hand_known_geometry_and_latency_units():
    zero = Location(0, 0)
    assert great_circle_km(zero, zero) == 0
    assert network_latency_ms(zero, zero) == 10
    quarter_earth = math.pi * 6371.0088 / 2
    assert great_circle_km(zero, Location(0, 90)) == pytest.approx(
        quarter_earth, abs=1e-8
    )
    assert network_latency_ms(zero, Location(0, 90)) == pytest.approx(
        10 + 0.02 * quarter_earth
    )
    assert great_circle_km(zero, Location(0, 180)) == pytest.approx(
        math.pi * EARTH_RADIUS_KM
    )


def test_geometry_symmetry_dateline_and_poles():
    a, b = Location(45, 179.9), Location(45, -179.9)
    assert 0 < great_circle_km(a, b) < 20
    assert great_circle_km(a, b) == pytest.approx(great_circle_km(b, a))
    assert great_circle_km(Location(90, 0), Location(90, 180)) == pytest.approx(
        0, abs=1e-8
    )
