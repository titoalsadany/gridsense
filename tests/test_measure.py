import warnings
import zlib

import numpy as np
import pandas as pd
import pytest

warnings.filterwarnings("ignore")

from conftest import requires_gridform  # noqa: E402
from gridsense import datasets, measure, recipe  # noqa: E402

SETTINGS = {"noise_rel_pq": 0.005, "noise_rel_v": 0.001, "energy_resolution_wh": 1.0,
            "voltage_resolution_v": 0.1, "nominal_phase_voltage_v": 230.0,
            "missing_point_rate": 0.005, "burst_start_rate": 0.0005, "burst_mean_steps": 8}
YEAR = 35136   # 366 days of quarter-hours (2016)
ID = "urban6-ev00-s0"


def _frames(steps=2000, meters=6, seed=1):
    rng = np.random.default_rng(seed)
    index = pd.date_range("2016-01-01", periods=steps, freq="15min")
    cols = [str(i) for i in range(meters)]
    p = pd.DataFrame(rng.uniform(0.1, 5.0, (steps, meters)), index=index, columns=cols)
    q = pd.DataFrame(rng.uniform(0.0, 2.0, (steps, meters)), index=index, columns=cols)
    v = pd.DataFrame(rng.uniform(0.95, 1.05, (steps, meters)), index=index, columns=cols)
    return p, q, v


def test_deterministic_per_seed_and_differs_across_seeds():
    p, q, v = _frames()
    a = measure.apply(p, q, v, SETTINGS, 0, ID)
    b = measure.apply(p, q, v, SETTINGS, 0, ID)
    c = measure.apply(p, q, v, SETTINGS, 1, ID)
    for x, y in zip(a, b):
        pd.testing.assert_frame_equal(x, y)
    assert not a[0].equals(c[0]) and not a[3].equals(c[3])
    other = measure.apply(p, q, v, SETTINGS, 0, "urban6-ev50-s0")   # dataset id is part of the RNG key
    assert not a[0].equals(other[0])


def test_rng_key_is_seed_and_crc32_of_id():
    p, q, v = _frames(steps=50, meters=2)
    rng = np.random.default_rng([3, zlib.crc32(ID.encode())])
    noise = rng.standard_normal(p.shape)
    mp, *_ = measure.apply(p, q, v, dict(SETTINGS, missing_point_rate=0.0, burst_start_rate=0.0), 3, ID)
    step = 1.0 / 0.25 / 1000
    expected = np.rint(p.values * (1 + SETTINGS["noise_rel_pq"] * noise) / step) * step
    np.testing.assert_allclose(mp.values, expected)


def test_missing_share_within_ten_percent_of_configured_total_on_full_year():
    p, q, v = _frames(steps=YEAR, meters=50)
    mask = measure.apply(p, q, v, SETTINGS, 0, ID)[3]
    # Configured total; overlaps of points and bursts make the true share slightly lower.
    total = SETTINGS["missing_point_rate"] + SETTINGS["burst_start_rate"] * SETTINGS["burst_mean_steps"]
    assert mask.values.mean() == pytest.approx(total, rel=0.10)


def test_bursts_exist_and_truncate_at_year_end():
    p, q, v = _frames(steps=YEAR, meters=20)
    mask = measure.apply(p, q, v, dict(SETTINGS, missing_point_rate=0.0), 0, ID)[3]
    assert mask.values.shape == (YEAR, 20)
    runs = []
    for col in mask.values.T:
        d = np.diff(np.concatenate([[0], col.astype(int), [0]]))
        runs += list(np.flatnonzero(d == -1) - np.flatnonzero(d == 1))
    assert max(runs) > 1 and np.mean(runs) == pytest.approx(8, rel=0.2)


def test_zero_readings_stay_zero():
    p, q, v = _frames()
    p.iloc[10:20, 0] = 0.0
    q.iloc[10:20, 1] = 0.0
    mp, mq, _, mask = measure.apply(p, q, v, dict(SETTINGS, missing_point_rate=0.0, burst_start_rate=0.0), 0, ID)
    assert (mp.iloc[10:20, 0] == 0).all() and (mq.iloc[10:20, 1] == 0).all()


def test_mask_is_shared_by_p_q_and_v():
    p, q, v = _frames(steps=YEAR, meters=4)
    mp, mq, mv, mask = measure.apply(p, q, v, SETTINGS, 0, ID)
    assert mask.dtypes.eq(bool).all() and mask.values.any()
    for m in (mp, mq, mv):
        assert (m.isna().values == mask.values).all()


def test_inputs_are_not_modified():
    p, q, v = _frames()
    before = [x.copy() for x in (p, q, v)]
    measure.apply(p, q, v, SETTINGS, 0, ID)
    for x, y in zip((p, q, v), before):
        pd.testing.assert_frame_equal(x, y)


def test_resolution_steps():
    p, q, v = _frames()
    mp, mq, mv, mask = measure.apply(p, q, v, SETTINGS, 0, ID)
    keep = ~mask.values
    for m, step in ((mp, 0.004), (mq, 0.004), (mv, 0.1 / 230.0)):
        k = m.values[keep] / step
        np.testing.assert_allclose(k, np.rint(k), atol=1e-6)


@requires_gridform
def test_load_measured_adds_meter_signals(tmp_path, monkeypatch):
    monkeypatch.setenv("GRIDSENSE_DATA", str(tmp_path))
    rec = recipe.load_recipe(recipe.DEFAULT_RECIPE)
    datasets.build(recipe.parse_id(ID, rec), rec)
    clean = datasets.load(ID, build_missing=False)
    ds = datasets.load(ID, measured=True, measure_seed=2, build_missing=False)
    again = datasets.load(ID, measured=True, measure_seed=2, build_missing=False)
    for name, frame in clean.signals.items():
        pd.testing.assert_frame_equal(ds.signals[name], frame)   # every clean signal untouched
    assert clean.mask is None
    mp = ds.signals["meter_p_kw"]
    bus = ds.elements["loads"].set_index("id").bus
    expected = clean.signals["vm_pu"][[str(bus[c]) for c in mp.columns]]
    expected.columns = mp.columns
    pd.testing.assert_frame_equal(ds.signals["meter_v_pu"], expected)
    for name in ("meter_p_kw_measured", "meter_q_kvar_measured", "meter_v_pu_measured"):
        assert ds.signals[name].shape == mp.shape and list(ds.signals[name].columns) == list(mp.columns)
        assert (ds.signals[name].isna().values == ds.mask.values).all()
    assert ds.mask.values.any() and ds.mask.dtypes.eq(bool).all()
    pd.testing.assert_frame_equal(ds.signals["meter_p_kw_measured"], again.signals["meter_p_kw_measured"])
