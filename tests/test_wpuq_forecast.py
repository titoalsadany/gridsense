"""WPuQ source for the forecasting harness (spec docs/specs/2026-12-14-district-wpuq-forecasting.md)."""
import os
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from dateutil.easter import easter

warnings.filterwarnings("ignore")

from gridsense.suite import wpuq_source as ws  # noqa: E402

NAN = np.nan


def _wide(days=10, start="2018-01-01"):
    idx = pd.date_range(start, periods=days * 96, freq="15min", tz="UTC")
    rng = np.random.default_rng(0)
    cols = {"TRANSFORMER": rng.normal(50, 5, len(idx))}
    for h in ("SFH3", "SFH4", "SFH5"):
        cols[h] = rng.normal(1, 0.2, len(idx))
        cols[f"{h}_HP"] = rng.normal(2, 0.5, len(idx))
    return pd.DataFrame(cols, index=idx)


def test_holidays_lower_saxony_match_easter_offsets():
    for year in (2018, 2019, 2020):
        e = easter(year)
        for off in (-2, 1, 39, 50):   # Good Friday, Easter Monday, Ascension, Whit Monday
            assert e + pd.Timedelta(days=off) in ws.HOLIDAYS_NI
        for md in ("01-01", "05-01", "10-03", "10-31", "12-25", "12-26"):
            assert pd.Timestamp(f"{year}-{md}").date() in ws.HOLIDAYS_NI
    assert len(ws.HOLIDAYS_NI) == 30


def test_select_homes_by_coverage_in_every_year():
    w = pd.concat([_wide(10, "2018-01-01"), _wide(10, "2019-01-01")])
    in19 = w.index.year == 2019
    w.loc[in19, "SFH4"] = np.where(np.arange(in19.sum()) % 2, NAN, 1.0)   # household 50 % covered in 2019
    w.loc[~in19, "SFH5_HP"] = NAN                                           # heat pump unmetered in 2018
    homes, excluded = ws.select_homes(w, [2018, 2019])
    assert homes == ["SFH3"]
    assert excluded == {"2018": ["SFH5", "SFH5_HP"], "2019": ["SFH4", "SFH4_HP"]}
    assert ws.select_homes(w, [2018])[0] == ["SFH3", "SFH4"]


def test_target_frame_never_fills_nan():
    w = _wide(2)
    w.iloc[5, w.columns.get_loc("SFH3_HP")] = NAN
    w.iloc[7, w.columns.get_loc("SFH3")] = NAN
    f = ws.target_frame(w, ["SFH3"])
    assert list(f.columns) == ["transformer", "home_total:SFH3", "home_household:SFH3", "heat_pump:SFH3"]
    tot = f["home_total:SFH3"]
    assert np.isnan(tot.iloc[[5, 7]]).all() and tot.isna().sum() == 2
    np.testing.assert_allclose(tot.dropna(), (w.SFH3 + w.SFH3_HP).dropna(), rtol=0, atol=1e-12)
    assert f["heat_pump:SFH3"].isna().sum() == 1 and f["home_household:SFH3"].isna().sum() == 1
    parts = ws.by_target(f)
    assert list(parts["home_total"].columns) == ["SFH3"] and list(parts["transformer"].columns) == ["transformer"]


def test_split_window_steps_from_the_repo_config():
    w = ws.split_window("main")
    assert w.steps("train", 15) == slice(120 * 96, (365 + 365) * 96)          # 1 May 2018 .. 31 Dec 2019
    assert w.steps("val", 15).start == 730 * 96 and w.steps("validation", 15) == w.steps("val", 15)
    assert w.steps("test", 15).stop == (365 + 365 + 366) * 96                # 31 Dec 2020 23:45 is the last step
    assert w.years() == [2018, 2019, 2020]


def _design_inputs(n_days=20, seed=1):
    idx = pd.date_range(ws.ORIGIN, periods=n_days * 96, freq="15min")
    rng = np.random.default_rng(seed)
    series = {"a": rng.normal(5, 1, len(idx)), "b": rng.normal(2, 1, len(idx))}
    meta = {"a": {"pv_home": 0, "series_code": 0}, "b": {"pv_home": 1, "series_code": 1}}
    weather = pd.DataFrame({"temp_c": rng.normal(5, 3, len(idx)), "ghi_wm2": rng.uniform(0, 500, len(idx))})
    return series, meta, weather, idx


@pytest.mark.parametrize("h", [1, 4, 96])
def test_wpuq_features_use_no_future_values(h):
    """Lags and weather at forecast time t use nothing after t; perfect_weather (named) is the only exception."""
    series, meta, weather, idx = _design_inputs()
    t0 = 15 * 96 + 37
    later = lambda a: np.concatenate([a[:t0 + 1], a[t0 + 1:] * 10 + 1000])   # noqa: E731
    s2 = {k: later(v) for k, v in series.items()}
    w2 = weather.apply(lambda c: pd.Series(later(c.to_numpy())))
    for perfect in (False, True):
        X, _, key, t, _ = ws.design(series, meta, weather, idx, h, 96, perfect)
        X2, _, key2, t2, _ = ws.design(s2, meta, w2, idx, h, 96, perfect)
        past, past2 = t <= t0, t2 <= t0
        assert (t == t0).sum() == 2 and np.array_equal(t[past], t2[past2])
        same = np.array_equal(X[past], X2[past2])
        assert same is (not perfect), f"perfect_weather={perfect}"


def test_design_drops_and_counts_nan_rows():
    series, meta, weather, idx = _design_inputs()
    h, n = 4, len(idx)
    _, _, _, _, base = ws.design(series, meta, weather, idx, h, 96)
    series["a"][14 * 96] = NAN
    X, y, key, t, dropped = ws.design(series, meta, weather, idx, h, 96)
    assert not np.isnan(X).any() and not np.isnan(y).any()
    gone = set(range(14 * 96 - h, 14 * 96 + 96)) - set(t[key == 0])   # as target, as lag 0..8 and in the 24-h mean
    assert 14 * 96 - h in gone and 14 * 96 + 95 in gone and 14 * 96 + 96 + 4 not in gone
    assert dropped > base and dropped == 2 * (n - h) - len(y)


REAL = Path(os.environ.get("GRIDSENSE_DATA") or Path.home() / "gridsense-data") / "wpuq" / "card.json"


@pytest.mark.skipif(not REAL.is_file(), reason="WPuQ build not present")
def test_real_home_total_is_household_plus_heat_pump():
    from gridsense import wpuq
    meters, _ = wpuq.load()
    wide = ws.wide_p(meters, ws.grid(meters))
    homes, _ = ws.select_homes(wide, ws.split_window("main").years())
    f = ws.target_frame(wide, homes)
    assert homes and len(f) == (365 + 365 + 366) * 96
    for h in homes:
        ok = f[f"home_total:{h}"].notna()
        np.testing.assert_allclose(f.loc[ok, f"home_total:{h}"],
                                   f.loc[ok, f"home_household:{h}"] + f.loc[ok, f"heat_pump:{h}"], rtol=0, atol=1e-9)
        assert (ok == (f[f"home_household:{h}"].notna() & f[f"heat_pump:{h}"].notna())).all()
