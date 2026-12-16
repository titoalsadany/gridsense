"""WPuQ loader (spec docs/specs/2026-12-14-meters-wpuq-loader.md): synthetic HDF5 files written with h5py."""
import json
import os
import warnings
from pathlib import Path

import h5py
import numpy as np
import pandas as pd
import pytest

warnings.filterwarnings("ignore")

from gridsense import wpuq  # noqa: E402
from gridsense.__main__ import main  # noqa: E402

T0 = 1546300800   # 2019-01-01 00:00 UTC
N = 8


def _table(f, group, columns, index):
    dt = np.dtype([("index", "<i8")] + [(c, "<f8") for c in columns])
    rows = np.zeros(len(index), dtype=dt)
    rows["index"] = index
    for c, values in columns.items():
        rows[c] = values
    f.create_dataset(f"{group}/table", data=rows)


def _series(seed, scale=1000.0):
    return np.random.default_rng(seed).uniform(-0.2, 1.0, N) * scale


def write_year(path, index=None):
    """Two homes (SFH10 without PV and with a heat pump, SFH13 with PV), the transformer and one PV inverter."""
    index = np.arange(T0, T0 + 900 * N, 900) if index is None else np.asarray(index)
    src = {}
    with h5py.File(path, "w") as f:
        def add(group, key, seed, volts=True):
            p, q = _series(seed), _series(seed + 100)
            cols = {"P_TOT": p, "Q_TOT": q}
            if volts:
                cols.update({"U_1": np.full(N, 230.0), "U_2": np.full(N, 232.0), "U_3": np.full(N, np.nan)})
            if key == "SFH10":
                p[3] = np.nan   # missing values stay missing
            _table(f, group, cols, index)
            src[key] = cols
        add("NO_PV/SFH10/HOUSEHOLD", "SFH10", 1)
        add("NO_PV/SFH10/HEATPUMP", "SFH10_HP", 2, volts=False)
        add("WITH_PV/SFH13/HOUSEHOLD", "SFH13", 3)
        add("MISC/ES1/TRANSFORMER", "TRANSFORMER", 4)
        add("MISC/PV1/PV/INVERTER/EAST", "PV_EAST", 5)
    return src


def write_weather(path, temp, ghi):
    """temp, ghi: lists of (unix seconds, value); stored with a nanosecond index like the real files."""
    with h5py.File(path, "w") as f:
        for var, col, readings in (("TEMPERATURE_TOTAL", "TEMPERATURE:TOTAL", temp),
                                   ("SOLAR_IRRADIANCE_GLOBAL", "SOLAR_IRRADIANCE:GLOBAL", ghi)):
            dt = np.dtype([("index", "<i8"), (col, "<f8")])
            rows = np.array([(int(s) * 10**9, v) for s, v in readings], dtype=dt)
            f.create_dataset(f"WEATHER_SERVICE/IN/WEATHER_{var}/table", data=rows)


def test_read_year_tidy_shape_and_units(tmp_path):
    path = tmp_path / "2019_data_15min.hdf5"
    src = write_year(path)
    df = wpuq.read_year(path)
    assert list(df.columns) == ["time", "id", "kind", "p_kw", "q_kvar", "v_v", "pv_home"]
    assert len(df) == 5 * N
    assert str(df["time"].dt.tz) == "UTC"
    assert df["time"].min() == pd.Timestamp("2019-01-01", tz="UTC")
    kinds = df.groupby("id", observed=True)["kind"].first().astype(str).to_dict()
    assert kinds == {"SFH10": "home", "SFH10_HP": "heat_pump", "SFH13": "home",
                     "TRANSFORMER": "transformer", "PV_EAST": "pv"}
    pv_home = df.groupby("id", observed=True)["pv_home"].first().to_dict()
    assert pv_home == {"SFH10": False, "SFH10_HP": False, "SFH13": True, "TRANSFORMER": False, "PV_EAST": False}
    for key, cols in src.items():
        m = df[df["id"] == key].sort_values("time")
        np.testing.assert_array_equal(m["p_kw"].to_numpy(), cols["P_TOT"] / 1000)
        np.testing.assert_array_equal(m["q_kvar"].to_numpy(), cols["Q_TOT"] / 1000)
    v = df.set_index("id")["v_v"]
    assert (v.loc["SFH13"] == 231.0).all()            # mean of the available phases (U_3 is NaN)
    assert v.loc["SFH10_HP"].isna().all()             # heat pumps have no U
    assert df.loc[df["id"] == "SFH10", "p_kw"].isna().sum() == 1   # NaN stays NaN


def test_energy_is_conserved_per_meter(tmp_path):
    path = tmp_path / "2019_data_15min.hdf5"
    src = write_year(path)
    df = wpuq.read_year(path)
    for key, cols in src.items():
        loaded = df.loc[df["id"] == key, "p_kw"].sum() * 0.25          # pandas skips NaN
        source = np.nansum(cols["P_TOT"] / 1000 * 0.25)
        assert abs(loaded - source) < 1e-9


def test_duplicate_index_raises(tmp_path):
    index = np.arange(T0, T0 + 900 * N, 900)
    index[4] = index[3]
    path = tmp_path / "2019_data_15min.hdf5"
    write_year(path, index)
    with pytest.raises(ValueError, match="duplicate"):
        wpuq.read_year(path)


def test_non_increasing_index_raises(tmp_path):
    index = np.arange(T0, T0 + 900 * N, 900)
    index[[3, 4]] = index[[4, 3]]
    path = tmp_path / "2019_data_15min.hdf5"
    write_year(path, index)
    with pytest.raises(ValueError, match="increasing"):
        wpuq.read_year(path)


def test_wrong_step_raises(tmp_path):
    path = tmp_path / "2019_data_15min.hdf5"
    write_year(path, np.arange(T0, T0 + 600 * N, 600))
    with pytest.raises(ValueError, match="step"):
        wpuq.read_year(path)


def test_weather_bins_average_duplicates_and_leave_empty_bins_nan(tmp_path):
    path = tmp_path / "2019_weather.hdf5"
    temp = [(T0 - 3600, 99.0),                        # before the grid of the files' years: dropped
            (T0, 10.0), (T0, 20.0), (T0 + 300, 30.0),   # duplicate at T0 averaged first: (15 + 30) / 2
            (T0 + 1800, 5.0)]                         # bin 2; bin 1 empty
    ghi = [(T0 + 60, 100.0), (T0 + 899, 200.0)]
    write_weather(path, temp, ghi)
    w = wpuq.read_weather([path])
    assert list(w.columns) == ["time", "temp_c", "ghi_wm2"]
    assert len(w) == 35040                            # the 2019 UTC 15-min grid
    assert w["time"].iloc[0] == pd.Timestamp("2019-01-01", tz="UTC")
    assert w["time"].iloc[-1] == pd.Timestamp("2019-12-31 23:45", tz="UTC")
    assert w["temp_c"].iloc[0] == pytest.approx(22.5)
    assert np.isnan(w["temp_c"].iloc[1])
    assert w["temp_c"].iloc[2] == 5.0
    assert w["ghi_wm2"].iloc[0] == 150.0
    assert w["ghi_wm2"].iloc[1:].isna().all()


def test_weather_next_files_head_fills_the_previous_years_last_bins(tmp_path):
    """The files follow the local-time year: the 2019 file stops at 2019-12-31 23:00 UTC and the 2020 file starts
    with 2019-12-31 23:00-23:55 UTC. Both files are binned together, so those readings fill 2019's last bins."""
    t2300 = int(pd.Timestamp("2019-12-31 23:00", tz="UTC").timestamp())
    t2020 = int(pd.Timestamp("2020-01-01", tz="UTC").timestamp())
    write_weather(tmp_path / "2019_weather.hdf5", [(t2300, 1.0)], [(t2300, 10.0)])
    write_weather(tmp_path / "2020_weather.hdf5",
                  [(t2300, 3.0), (t2300 + 300, 4.0), (t2300 + 1200, 6.0), (t2300 + 2700, 8.0), (t2020, 9.0)],
                  [(t2300 + 900, 20.0), (t2020, 30.0)])
    w = wpuq.read_weather([tmp_path / "2019_weather.hdf5", tmp_path / "2020_weather.hdf5"]).set_index("time")
    assert len(w) == 35040 + 35136                    # one grid over both years
    at = lambda hm: w.loc[pd.Timestamp(f"2019-12-31 {hm}", tz="UTC")]   # noqa: E731
    assert at("23:00")["temp_c"] == pytest.approx(((1.0 + 3.0) / 2 + 4.0) / 2)   # same timestamp first, then bin
    assert at("23:15")["temp_c"] == 6.0               # from the 2020 file's head
    assert np.isnan(at("23:30")["temp_c"])
    assert at("23:45")["temp_c"] == 8.0
    assert at("23:15")["ghi_wm2"] == 20.0
    assert w.loc[pd.Timestamp("2020-01-01", tz="UTC"), "temp_c"] == 9.0


@pytest.fixture
def raw_dir(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    for year in (2018, 2019, 2020):
        start = int(pd.Timestamp(f"{year}-01-01", tz="UTC").timestamp())
        write_year(raw / f"{year}_data_15min.hdf5", np.arange(start, start + 900 * N, 900))
        write_weather(raw / f"{year}_weather.hdf5", [(start, 1.0)], [(start, 2.0)])
    return raw


def test_build_writes_parquet_and_card_and_reuses(raw_dir, tmp_path):
    out = wpuq.build(raw_dir, tmp_path / "data")
    assert out == tmp_path / "data" / "wpuq"
    card = json.loads((out / "card.json").read_text(encoding="utf-8"))
    assert card["licence"] == "CC BY 4.0"
    assert card["doi"] == "10.5281/zenodo.5642902"
    assert set(card["sha256"]) == {f"{y}_{s}.hdf5" for y in (2018, 2019, 2020) for s in ("data_15min", "weather")}
    assert card["rows"]["2019"] == {"heat_pump": N, "home": 2 * N, "pv": N, "transformer": N}
    assert "h5py" in card["versions"]
    meters, weather = wpuq.load(tmp_path / "data")
    assert len(meters) == 3 * 5 * N
    assert len(weather) == 35040 + 35040 + 35136
    stamp = (out / "card.json").stat().st_mtime_ns
    wpuq.build(raw_dir, tmp_path / "data")
    assert (out / "card.json").stat().st_mtime_ns == stamp       # reused
    wpuq.build(raw_dir, tmp_path / "data", force=True)
    assert (out / "card.json").stat().st_mtime_ns != stamp       # rebuilt


def test_cli_build_and_card(raw_dir, tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("GRIDSENSE_DATA", str(tmp_path / "data"))
    monkeypatch.setattr(wpuq, "default_raw_dir", lambda root=None: raw_dir)
    assert main(["wpuq", "card"]) == 1                 # not built yet
    assert main(["wpuq", "build"]) == 0
    out = capsys.readouterr().out
    assert "wpuq_15min.parquet" in out and "MB" in out
    assert main(["wpuq", "card"]) == 0
    assert json.loads(capsys.readouterr().out)["licence"] == "CC BY 4.0"


REAL = Path(os.environ.get("GRIDSENSE_DATA") or Path.home() / "gridsense-data") / "raw" / "wpuq"


@pytest.mark.skipif(not (REAL / "2019_data_15min.hdf5").is_file(),
                    reason=f"WPuQ raw files absent ({REAL})")
def test_real_2019_file():
    df = wpuq.read_year(REAL / "2019_data_15min.hdf5")
    homes = df.loc[df["kind"] == "home", "id"].unique()
    assert len(homes) == 37
    assert df["time"].nunique() == 35040
    tr = df[df["kind"] == "transformer"]
    assert len(tr) == 35040 and tr["p_kw"].isna().mean() == 0


@pytest.mark.skipif(not (REAL / "2019_data_15min.hdf5").is_file(),
                    reason=f"WPuQ raw files absent ({REAL})")
def test_real_2019_transformer_energy_matches_the_hdf5():
    with h5py.File(REAL / "2019_data_15min.hdf5", "r") as f:
        p_tot = f["MISC/ES1/TRANSFORMER/table"][()]["P_TOT"]
    source_kwh = float(np.nansum(p_tot / 1000 * 0.25))
    df = wpuq.read_year(REAL / "2019_data_15min.hdf5")
    loaded_kwh = float(df.loc[df["id"] == "TRANSFORMER", "p_kw"].sum() * 0.25)
    assert loaded_kwh == pytest.approx(source_kwh, rel=1e-9, abs=0)
    assert round(source_kwh / 1000, 1) == 598.7                    # MWh
