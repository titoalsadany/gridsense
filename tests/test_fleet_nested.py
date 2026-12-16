import hashlib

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
    # sha256 over home, arrival, departure, energy_kwh bytes, computed before make_nested_fleet was added
    f = make_fleet(HOMES, 7, CFG, 42)
    h = hashlib.sha256()
    for a in (f.home, f.arrival, f.departure, f.energy_kwh):
        h.update(np.ascontiguousarray(a).tobytes())
    assert h.hexdigest() == "9563ad38d514e849f98ea713feb0a59ccd97b5f096bd4c0d0b4e465465189473"
