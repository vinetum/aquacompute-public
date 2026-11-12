"""Invented regional examples, not operator measurements or a calibrated dataset."""

from dataclasses import replace
from types import MappingProxyType

from .models import SCENARIOS, Facility, Location

# City-level locations identify fictional model regions, not real data centers.
# WUE is an assumed on-site CONSUMPTIVE proxy per IT kWh (not published usage).
FACILITIES = (
    Facility(
        "dallas", "Dallas", Location(32.78, -96.80), 24, 1.35, 1.2, 0.4, 0.38, 0.09
    ),
    Facility(
        "austin", "Austin", Location(30.27, -97.74), 16, 1.25, 0.9, 0.5, 0.34, 0.10
    ),
    Facility(
        "virginia",
        "Northern Virginia",
        Location(38.95, -77.45),
        32,
        1.30,
        0.7,
        0.7,
        0.30,
        0.11,
    ),
    Facility(
        "portland", "Portland", Location(45.52, -122.68), 20, 1.20, 0.4, 1.1, 0.16, 0.08
    ),
    Facility(
        "phoenix", "Phoenix", Location(33.45, -112.07), 16, 1.50, 1.8, 0.3, 0.42, 0.12
    ),
    Facility(
        "chicago", "Chicago", Location(41.88, -87.63), 24, 1.25, 0.6, 0.8, 0.32, 0.10
    ),
    Facility(
        "atlanta", "Atlanta", Location(33.75, -84.39), 20, 1.40, 1.0, 0.6, 0.36, 0.09
    ),
    Facility(
        "sanjose", "San Jose", Location(37.34, -121.89), 16, 1.22, 0.3, 0.4, 0.20, 0.15
    ),
)

BASE_ASSUMPTIONS = (
    "All site intensities, capacities and workloads are invented synthetic examples; no measurements or calibration.",
    "IT energy is duration_min/60 * slots_required * assumed per-slot power in [0.2,0.8] kW; sites share IT efficiency.",
    "Arrivals uniform in [0,120] minutes; short/batch/long mixture probabilities 0.65/0.30/0.05.",
    "Short: 1..5 min and 1/2 slots; batch: 5..30 min and 2/4 slots; long: 30..90 min and 4/8 slots.",
    "Origins jitter regional coordinates by +/-0.5 degrees; latency caps chosen from 20/50/100/150 ms.",
    "Deadline slack: 10% tight stress cases in [0.00005,0.001] min; otherwise [0.1,15] min; no queue.",
    "Latency is synthetic 10 + 0.02 * great-circle kilometers (Earth radius 6371.0088 km), not measured internet latency.",
    "Direct consumptive proxy uses IT kWh; grid water/carbon/cost use facility kWh; constants are not measured per-job rates.",
    "Excluded: idle power, network/embodied/supply-chain impacts, water withdrawals, congestion, migration and rebound.",
)

PRESET_ASSUMPTIONS = MappingProxyType(
    {
        "typical": "Typical: unchanged synthetic fixture; no actual typical operating conditions implied.",
        "heatwave": "Heatwave: all sites PUE +0.15 and on-site consumptive-intensity proxy *1.25; hypothetical cooling penalty.",
        "scarcity": "Scarcity: Austin, Dallas and Phoenix WUE proxy *1.5; hypothetical cooling-operation change, not a stress-weighted liter score.",
        "capacity": "Capacity: every site's slot capacity halved (floor, minimum 1); workload and intensities unchanged.",
    }
)


def facilities_for(scenario: str) -> tuple[Facility, ...]:
    if not isinstance(scenario, str) or scenario not in SCENARIOS:
        raise ValueError("Unknown synthetic scenario")
    sites = FACILITIES
    if scenario == "heatwave":
        sites = tuple(
            replace(s, pue=s.pue + 0.15, wue_l_per_kwh_it=s.wue_l_per_kwh_it * 1.25)
            for s in sites
        )
    elif scenario == "scarcity":
        sites = tuple(
            replace(s, wue_l_per_kwh_it=s.wue_l_per_kwh_it * 1.5)
            if s.id in {"austin", "dallas", "phoenix"}
            else s
            for s in sites
        )
    elif scenario == "capacity":
        sites = tuple(
            replace(s, capacity_slots=max(1, s.capacity_slots // 2)) for s in sites
        )
    return tuple(sorted(sites, key=lambda s: s.id))
