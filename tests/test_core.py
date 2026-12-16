import warnings

import numpy as np
import pytest
from conftest import requires_gridform

warnings.filterwarnings("ignore")

pytestmark = requires_gridform

from gridsense import anomaly, bridge, charging, forecast, powerflow, scenario  # noqa: E402


@pytest.fixture(scope="module")
def village():
    return bridge.load("rural3_2034")


@pytest.fixture(scope="module")
def fpf(village):
    return powerflow.FastPowerFlow(village.net)


def test_fast_powerflow_matches_pandapower(village, fpf):
    steps = [0, 4000, 17000, 30000, 35000]
    v = powerflow.validate(fpf, village.load_p, village.load_q, village.sgen_p, steps)
    assert v["pandapower_failed"] == 0 and v["fast_not_converged"] == 0
    assert v["max_abs_diff_vm_pu"] < 1e-6
    assert v["max_abs_diff_line_loading_pct"] < 1e-3
    assert v["max_abs_diff_trafo_loading_pct"] < 1e-3


def test_known_overload_fails(village, fpf):
    # Every load at four times its peak profile value must overload the 400 kVA transformer.
    step = int(village.load_p.sum(0).argmax())
    r = fpf.run(village.load_p[:, [step]] * 4, village.load_q[:, [step]] * 4, village.sgen_p[:, [step]] * 0)
    assert r.converged.all() and r.trafo_loading.max() > 100


def test_failed_calculation_is_reported_not_hidden(village, fpf):
    step = int(village.load_p.sum(0).argmax())
    r = fpf.run(village.load_p[:, [step]] * 400, village.load_q[:, [step]] * 400, village.sgen_p[:, [step]] * 0, max_iter=60)
    assert not r.converged.any()


def test_bridge_gridform_matches_simbench_package():
    a = bridge.load("urban6", source="gridform")
    b = bridge.load("urban6", source="simbench")
    assert a.steps == b.steps == 35136
    # GRIDFORM stores profiles quantised; totals agree to within 10 W at every quarter-hour.
    assert np.abs(a.load_p.sum(0) - b.load_p.sum(0)).max() < 1e-5
    assert np.abs(a.sgen_p.sum(0) - b.sgen_p.sum(0)).max() < 1e-5
    # Row by row (so a wrong element order fails): each element within half its quantisation step x its rating.
    with np.load(bridge.gridform_data_dir() / "simbench_urban6.year.npz", allow_pickle=False) as d:
        step = dict(zip(d["names"].tolist(), d["step"]))
        sgen_profile = dict(zip(d["sgen_names"].tolist(), d["sgen_profiles"].tolist()))
    net = a.net
    for arr_a, arr_b, half in (
            (a.load_p, b.load_p, [step[f"{p}_pload"] * abs(r) / 2 for p, r in zip(net.load.profile, net.load.p_mw)]),
            (a.load_q, b.load_q, [step[f"{p}_qload"] * abs(r) / 2 for p, r in zip(net.load.profile, net.load.q_mvar)]),
            (a.sgen_p, b.sgen_p, [step[sgen_profile[n]] * abs(r) / 2 for n, r in zip(net.sgen.name, net.sgen.p_mw)])):
        assert arr_a.shape == arr_b.shape
        assert (np.abs(arr_a - arr_b).max(1) <= np.array(half) * (1 + 1e-9) + 1e-12).all()


def test_forecast_features_use_no_future_values():
    y = np.random.default_rng(0).random(3000)
    x1 = forecast.features(y)
    y2 = y.copy()
    y2[2000:] += 100
    x2 = forecast.features(y2)
    assert np.allclose(x1[:2000], x2[:2000], equal_nan=True)


def test_water_fill_meets_energy_and_cap():
    level = np.array([50.0, 10.0, 20.0, 40.0, 5.0])
    alloc = charging._water_fill(level, 30.0, 11.0)
    assert abs(alloc.sum() - 30.0) < 1e-6
    assert (alloc <= 11.0 + 1e-9).all() and (alloc >= 0).all()
    assert alloc[4] >= alloc[0]


def test_smart_charging_delivers_every_kwh_within_windows(village):
    cfg = dict(ev_share=0.3, charger_kw=11.0, arrival_mean_h=18, arrival_std_h=1.5, departure_mean_h=7,
               departure_std_h=0.75, daily_km_median=35, daily_km_sigma=0.5, kwh_per_km=0.18, battery_kwh=60,
               plug_in_probability=0.8)
    homes = np.arange(len(village.net.load))
    fleet = scenario.make_fleet(homes, 30, cfg, seed=1)
    steps = 30 * 96
    base = village.load_p[:, :steps].sum(0) * 1000
    ev, unmet = charging.schedule(fleet, base, steps)
    wanted = fleet.energy_kwh[:, :29].sum()
    assert unmet < 1e-6
    assert ev.sum() * scenario.STEP_H >= wanted - 1e-6
    unc = scenario.uncontrolled(fleet, steps)
    assert abs(unc.sum() - ev.sum()) / unc.sum() < 0.05


def test_anomaly_labels_match_injections():
    rng = np.random.default_rng(0)
    meters = rng.random((20, 96 * 60))
    data, labels = anomaly.inject(meters, np.ones(96 * 60), np.arange(40, 60), rate=0.5, seed=3)
    changed = np.abs(data - meters).reshape(20, 60, 96).max(2) > 0
    assert (labels[:, :40] == 0).all()
    assert ((labels > 0) >= changed).all()
