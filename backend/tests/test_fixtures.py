from dataclasses import replace

import pytest
from app.simulation.fixtures import FACILITIES, facilities_for
from app.simulation.generator import generate_scenario
from app.simulation.models import SCENARIOS


def test_exact_eight_fictional_regions_and_variation():
    sites = facilities_for("typical")
    assert len(sites) == 8
    assert {s.region_label for s in sites} == {
        "Dallas",
        "Austin",
        "Northern Virginia",
        "Portland",
        "Phoenix",
        "Chicago",
        "Atlanta",
        "San Jose",
    }
    assert all(s.data_provenance == "synthetic_illustrative" for s in sites)
    for field in [
        "capacity_slots",
        "pue",
        "wue_l_per_kwh_it",
        "grid_water_l_per_kwh_facility",
    ]:
        assert len({getattr(s, field) for s in sites}) > 1


def test_preset_effects_are_exact_and_do_not_mutate_fixture():
    before = FACILITIES
    for base, hot, scarce, constrained in zip(*(facilities_for(s) for s in SCENARIOS)):
        assert hot == replace(
            base, pue=base.pue + 0.15, wue_l_per_kwh_it=base.wue_l_per_kwh_it * 1.25
        )
        assert scarce == (
            replace(base, wue_l_per_kwh_it=base.wue_l_per_kwh_it * 1.5)
            if base.id in {"austin", "dallas", "phoenix"}
            else base
        )
        assert constrained == replace(base, capacity_slots=base.capacity_slots // 2)
    assert FACILITIES == before
    snapshots = [generate_scenario(42, 50, name) for name in SCENARIOS]
    assert all(x.jobs == snapshots[0].jobs for x in snapshots)
    assert len({x.scenario_hash for x in snapshots}) == 4
    assert all("synthetic" in x.assumptions[0] for x in snapshots)
    assert "not a stress-weighted liter score" in snapshots[2].assumptions[-1]


@pytest.mark.parametrize("name", ["unknown", "", None, [], True])
def test_unknown_presets_fail_before_generation(name):
    with pytest.raises(ValueError):
        generate_scenario(scenario=name)
