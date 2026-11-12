"""Illustrative geometry-based network approximation, never measured latency."""

import math

from .models import Location

EARTH_RADIUS_KM = 6371.0088


def great_circle_km(origin: Location, destination: Location) -> float:
    lat1, lat2 = math.radians(origin.latitude), math.radians(destination.latitude)
    dlat = lat2 - lat1
    dlon = math.radians(destination.longitude - origin.longitude)
    hav = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    )
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(min(1, max(0, hav))))


def network_latency_ms(origin: Location, destination: Location) -> float:
    return 10 + 0.02 * great_circle_km(origin, destination)
