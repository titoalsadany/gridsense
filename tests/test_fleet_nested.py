import json
from pathlib import Path

import numpy as np
import pytest

from gridsense.scenario import make_fleet, make_nested_fleet

CFG = dict(ev_share=0.8, charger_kw=11.0, arrival_mean_h=18.0, arrival_std_h=1.5,
           departure_mean_h=7.0, departure_std_h=0.75, daily_km_median=35.0,
           daily_km_sigma=0.5, kwh_per_km=0.18, battery_kwh=60.0, plug_in_probability=0.8)
HOMES = np.arange(3, 103)


def test_fleet_homes_nested():
    sets = [set(make_nested_fleet(HOMES, s, 7, CFG, 5).home.tolist()) for s in (0.25, 0.5, 1.0)]
    assert sets[0] < sets[1] < sets[2]
    assert [len(s) for s in sets] == [25, 50, 100]
    f = make_nested_fleet(HOMES, 0.5, 7, CFG, 5)
    assert np.all(np.diff(f.home) > 0)


def test_home_sessions_independent_of_share():
    a = make_nested_fleet(HOMES, 0.25, 7, CFG, 5)
    b = make_nested_fleet(HOMES, 1.0, 7, CFG, 5)
    row = {int(h): i for i, h in enumerate(b.home)}
    for i, h in enumerate(a.home):
        j = row[int(h)]
        assert np.array_equal(a.arrival[i], b.arrival[j])
        assert np.array_equal(a.departure[i], b.departure[j])
        assert np.array_equal(a.energy_kwh[i], b.energy_kwh[j])


def test_share_zero_empty():
    f = make_nested_fleet(HOMES, 0.0, 7, CFG, 5)
    assert f.n == 0 and f.arrival.shape == (0, 7) and f.energy_kwh.shape == (0, 7)


def test_share_out_of_range():
    for s in (-0.1, 1.1):
        with pytest.raises(ValueError):
            make_nested_fleet(HOMES, s, 7, CFG, 5)


def test_make_fleet_unchanged():
    # Preserve the verified legacy sessions. Raw floating-point hashes vary by platform.
    reference = json.loads((Path(__file__).parent / "fixtures/legacy_fleet.json").read_text())
    fleet = make_fleet(HOMES, 7, CFG, 42)
    for name in ("home", "arrival", "departure"):
        np.testing.assert_array_equal(getattr(fleet, name), reference[name])
    np.testing.assert_allclose(fleet.energy_kwh, reference["energy_kwh"], rtol=1e-12, atol=1e-12)
    assert fleet.p_kw == CFG["charger_kw"]
    # Negative gates ensure the regression still rejects changed sessions.
    changed = fleet.arrival.copy()
    changed[0, 0] += 1
    with pytest.raises(AssertionError):
        np.testing.assert_array_equal(changed, reference["arrival"])
    changed = fleet.energy_kwh.copy()
    changed[0, 0] += 1e-6
    with pytest.raises(AssertionError):
        np.testing.assert_allclose(changed, reference["energy_kwh"], rtol=1e-12, atol=1e-12)
