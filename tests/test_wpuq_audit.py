"""WPuQ audit (spec docs/specs/2026-12-14-meters-wpuq-loader.md items 3-6): synthetic series with known gaps, flat
runs and residuals give exact numbers; the split config is validated."""
import warnings

import numpy as np
import pandas as pd
import pytest

warnings.filterwarnings("ignore")

from gridsense import wpuq, wpuq_audit as au  # noqa: E402

NAN = np.nan


def test_runs_finds_maximal_true_runs():
    starts, lengths = au.runs(np.array([1, 1, 0, 1, 0, 0, 1, 1, 1], bool))
    assert starts.tolist() == [0, 3, 6]
    assert lengths.tolist() == [2, 1, 3]


def test_meter_stats_gap_coverage_and_quantiles():
    p = np.array([1.0, NAN, NAN, NAN, 2.0, -1.0, NAN, 3.0])      # gaps of 3 and 1 steps
    s = au.meter_stats(p)
    assert s["steps"] == 8
    assert s["coverage"] == pytest.approx(4 / 8)
    assert s["gaps"] == 2
    assert s["longest_gap_h"] == pytest.approx(0.75)
    assert s["negative_share"] == pytest.approx(1 / 4)
    assert s["max"] == pytest.approx(3.0)
    assert s["p50"] == pytest.approx(1.5)


def test_flat_run_of_exactly_four_hours_counts():
    """16 identical 15-min values = exactly 4 h: counted (>= 4 h); 15 identical values are not."""
    p = np.concatenate([[0.5], np.full(16, 1.25), [0.7], np.full(15, 2.0), [0.1]])
    s = au.meter_stats(p)
    assert s["flat_runs"] == 1
    assert s["flat_hours"] == pytest.approx(4.0)
    assert s["flat_zero_hours"] == pytest.approx(0.0)


def test_flat_run_is_broken_by_nan_and_zero_runs_are_reported():
    p = np.concatenate([np.full(10, 0.0), [NAN], np.full(10, 0.0), np.full(20, 0.0), [1.0]])
    s = au.meter_stats(p)                       # 10 zeros | NaN | 30 zeros (7.5 h)
    assert s["flat_runs"] == 1
    assert s["flat_hours"] == pytest.approx(7.5)
    assert s["flat_zero_hours"] == pytest.approx(7.5)


def test_all_nan_meter_has_no_quantiles():
    s = au.meter_stats(np.full(5, NAN))
    assert s["coverage"] == 0.0 and s["gaps"] == 1 and s["longest_gap_h"] == pytest.approx(1.25)
    assert s["p50"] is None and s["negative_share"] is None


def _wide(n=96):
    t = pd.date_range("2019-03-01", periods=n, freq="15min", tz="UTC")
    rng = np.random.default_rng(0)
    home = rng.uniform(0.1, 2.0, n)
    hp = rng.uniform(0.0, 3.0, n)
    pv = np.clip(np.sin(np.linspace(0, np.pi, n)), 0, None) * 4.0      # generation, positive like WPuQ
    return pd.DataFrame({"SFH1": home, "SFH1_HP": hp, "PV_EAST": pv,
                         "TRANSFORMER": home + hp - pv + 2.0}, index=t)


def test_residual_recovers_a_known_constant():
    """transformer = homes + heat pumps - PV + 2 kW: adding PV back leaves exactly 2 kW at every step."""
    w = _wide()
    w.iloc[5, 0] = NAN                                              # a step with a missing meter is not used
    r = au.residual(w, pv_sign=+1)
    assert len(r) == len(w) - 1
    assert np.allclose(r.to_numpy(), 2.0)
    summary = au.residual_summary(r, w["TRANSFORMER"])
    assert summary["steps"] == len(w) - 1
    assert summary["energy_share"] == pytest.approx(2.0 * len(r) / w["TRANSFORMER"].drop(w.index[5]).sum())
    assert summary["p50"] == pytest.approx(2.0)
    assert len(summary["hourly_mean"]) == 24
    assert summary["hourly_mean"][0] == pytest.approx(2.0)


def test_residual_pv_sign_conventions():
    w = _wide()
    pv = w["PV_EAST"].to_numpy()
    assert np.allclose(au.residual(w, pv_sign=0).to_numpy(), 2.0 - pv)
    assert np.allclose(au.residual(w, pv_sign=-1).to_numpy(), 2.0 - 2 * pv)


def test_residual_with_no_complete_step_is_empty_and_summary_is_null():
    w = _wide()
    w["SFH1"] = NAN
    r = au.residual(w, pv_sign=-1)
    assert r.empty
    s = au.residual_summary(r, w["TRANSFORMER"])
    assert s["steps"] == 0 and s["energy_share"] is None and s["p50"] is None


def _with_low_coverage_home():
    """_wide plus home SFH2 (1 kW, first half NaN: 50 % coverage) and its heat pump SFH2_HP (1 kW, complete).
    The transformer carries both, so with SFH2 and SFH2_HP left out the PV-added-back residual is 2 + 1 + 1 kW."""
    w = _wide()
    w["SFH2"] = 1.0
    w["SFH2_HP"] = 1.0
    w["TRANSFORMER"] += 2.0
    w.iloc[:48, w.columns.get_loc("SFH2")] = NAN
    return w


def test_consistency_excludes_a_low_coverage_home_with_its_heat_pump():
    c = au.consistency(_with_low_coverage_home(), {"with_pv": -1, "pv_added_back": +1})
    assert au.MIN_COVERAGE == 0.8
    assert c["excluded"] == ["SFH2", "SFH2_HP"]          # the home's heat pump goes with it
    assert c["meters_used"] == 4                          # SFH1, SFH1_HP, PV_EAST, TRANSFORMER
    assert c["homes_used"] == 1
    assert c["steps"] == 96                               # without the exclusion only the 48 steps with SFH2
    assert c["months"] == ["2019-03"]
    r = c["pv_added_back"]
    assert r["steps"] == 96 and r["p50"] == pytest.approx(4.0) and r["p99"] == pytest.approx(4.0)


def test_consistency_midday_difference_is_twice_the_pv_at_10_to_13_utc():
    w = _wide()
    c = au.consistency(w, {"with_pv": -1, "pv_added_back": +1})
    assert c["excluded"] == [] and c["homes_used"] == 1
    pv = w["PV_EAST"]
    expected = 2 * pv[(pv.index.hour >= 10) & (pv.index.hour < 13)].mean()
    assert c["midday_difference_kw"] == pytest.approx(expected)
    assert c["midday_hours_utc"] == [10, 13]


def test_run_above_counts_consecutive_steps_through_the_peak():
    s = pd.Series([1.0, 5.0, 6.0, 9.0, 7.0, 1.0, 8.0])
    assert au.run_above(s, 3, 4.5) == (1, 4)                         # steps 1..4 (inclusive) are above 4.5
    assert au.run_above(s, 6, 4.5) == (6, 6)


def test_peak_verdict():
    assert au.peak_verdict(130.0, 112.0, 100.0, 140.0)[0] == "suspect"
    label, reason = au.peak_verdict(130.0, 112.0, 150.0, 140.0)
    assert label == "plausible load" and "homes show the same peak" in reason and "130.0" in reason
    assert au.peak_verdict(100.0, 112.0, 100.0, 140.0)[0] == "plausible load"


def test_home_ids_by_year_appear_and_disappear():
    t = lambda y: pd.Timestamp(f"{y}-06-01", tz="UTC")              # noqa: E731
    m = pd.DataFrame({"time": [t(2018), t(2018), t(2018), t(2019), t(2019), t(2019)],
                      "id": ["SFH1", "SFH2", "TRANSFORMER", "SFH2", "SFH3", "SFH3_HP"],
                      "kind": ["home", "home", "transformer", "home", "home", "heat_pump"]})
    out = au.home_ids_by_year(m)
    assert out["2018"] == {"homes": ["SFH1", "SFH2"], "count": 2, "appear": None, "disappear": None}
    assert out["2019"] == {"homes": ["SFH2", "SFH3"], "count": 2, "appear": ["SFH3"], "disappear": ["SFH1"]}


def test_split_part_steps_and_transformer_coverage():
    t = pd.date_range("2019-01-01", periods=96 * 2, freq="15min", tz="UTC")
    p = np.ones(len(t))
    p[:48] = NAN                                                    # first half of day 1 missing
    tr = pd.Series(p, index=t)
    parts = {"train": (t[0], t[95]), "test": (t[96], t[-1])}
    out = au.split_coverage(tr, parts)
    assert out["train"]["steps"] == 96 and out["train"]["transformer_coverage"] == pytest.approx(0.5)
    assert out["test"]["steps"] == 96 and out["test"]["transformer_coverage"] == pytest.approx(1.0)


# ---------------------------------------------------------------- splits

def _toml(tmp_path, body):
    path = tmp_path / "split.toml"
    path.write_text(body, encoding="utf-8")
    return path


def test_split_main_and_precovid_from_the_repo_config():
    main = wpuq.split("main")
    assert list(main) == ["train", "validation", "test"]
    assert main["train"] == (pd.Timestamp("2018-05-01 00:00", tz="UTC"), pd.Timestamp("2019-12-31 23:45", tz="UTC"))
    assert main["validation"][0] == pd.Timestamp("2020-01-01", tz="UTC")
    assert main["test"] == (pd.Timestamp("2020-04-01", tz="UTC"), pd.Timestamp("2020-12-31 23:45", tz="UTC"))
    pre = wpuq.split("precovid")
    assert pre["train"][1] == pd.Timestamp("2019-08-31 23:45", tz="UTC")
    assert pre["validation"] == (pd.Timestamp("2019-09-01", tz="UTC"), pd.Timestamp("2019-10-31 23:45", tz="UTC"))
    assert pre["test"] == (pd.Timestamp("2019-11-01", tz="UTC"), pd.Timestamp("2020-02-29 23:45", tz="UTC"))


def test_split_rejects_overlap(tmp_path):
    path = _toml(tmp_path, '[s]\ntrain = ["2018-05-01", "2019-12-31"]\nvalidation = ["2019-12-31", "2020-03-31"]\n'
                           'test = ["2020-04-01", "2020-12-31"]\n')
    with pytest.raises(ValueError, match="overlap"):
        wpuq.split("s", path)


def test_split_rejects_out_of_order(tmp_path):
    path = _toml(tmp_path, '[s]\ntrain = ["2019-01-01", "2019-12-31"]\nvalidation = ["2018-05-01", "2018-08-31"]\n'
                           'test = ["2020-04-01", "2020-12-31"]\n')
    with pytest.raises(ValueError, match="chronological"):
        wpuq.split("s", path)


def test_split_rejects_reversed_part_and_out_of_range_and_unknown(tmp_path):
    rev = _toml(tmp_path, '[s]\ntrain = ["2019-01-01", "2018-12-31"]\nvalidation = ["2020-01-01", "2020-02-01"]\n'
                          'test = ["2020-04-01", "2020-12-31"]\n')
    with pytest.raises(ValueError, match="chronological"):
        wpuq.split("s", rev)
    out = _toml(tmp_path, '[s]\ntrain = ["2018-05-01", "2019-12-31"]\nvalidation = ["2020-01-01", "2020-03-31"]\n'
                          'test = ["2020-04-01", "2021-01-31"]\n')
    with pytest.raises(ValueError, match="data range"):
        wpuq.split("s", out)
    with pytest.raises(KeyError):
        wpuq.split("nope", out)


def test_split_rejects_a_date_with_a_time(tmp_path):
    path = _toml(tmp_path, '[s]\ntrain = ["2018-05-01", "2019-12-31 12:00"]\nvalidation = ["2020-01-01", '
                           '"2020-03-31"]\ntest = ["2020-04-01", "2020-12-31"]\n')
    with pytest.raises(ValueError, match="bare date"):
        wpuq.split("s", path)


def test_coverage_is_measured_over_the_transformers_metered_steps():
    """2018 metering starts in spring: a home metered whenever the transformer is must be kept."""
    import numpy as np
    from gridsense.wpuq_audit import covered, TRANSFORMER
    t = np.r_[np.full(6, np.nan), np.ones(4)]
    wide = pd.DataFrame({TRANSFORMER: t, "SFH1": t.copy()})
    kept, dropped = covered(wide)
    assert dropped == [] and "SFH1" in kept.columns
