"""The forecast runner on a WPuQ-shaped source (spec docs/specs/2026-12-14-district-wpuq-forecasting.md, approach A).

A tiny synthetic WPuQ build (90 days from 1 Jan 2018, two covered homes, one home whose heat pump is half metered)
is run end to end through `runner.run` with an injected loader and a split file in tmp_path; nothing reads the
real build.
"""
import json
import warnings

import numpy as np
import pandas as pd
import pytest

warnings.filterwarnings("ignore")

from gridsense import wpuq  # noqa: E402
from gridsense.suite import heatpump, runner, wpuq_source  # noqa: E402

DAYS = 90
NAN_DAY = 66             # a test day on which the transformer has no values
SPLIT = """[tiny]
train = ["2018-01-01", "2018-02-18"]
validation = ["2018-02-19", "2018-03-04"]
test = ["2018-03-05", "2018-03-25"]
"""
TEST_DAYS = (63, 83)     # first and last day of the tiny split's test part (day 0 = 1 Jan 2018)
MODELS = ["persistence", "seasonal_week", "pwcf", "slot_extreme_28d", "gbm_point", "gbm_quantile", "gbm_conformal",
          "pwcf_conformal", "slot_extreme_28d_conformal", "gbm_quantile_perfect_weather",
          "gbm_conformal_perfect_weather"]


def fake_wpuq():
    """(meters, weather) shaped like `wpuq.load()`: long meter table time, id, kind, p_kw, pv_home."""
    n = DAYS * 96
    time = pd.date_range(wpuq_source.ORIGIN, periods=n, freq="15min")
    rng = np.random.default_rng(3)
    tod = np.arange(n) % 96 / 96
    temp = 5 + 4 * np.sin(2 * np.pi * (tod - 0.4)) + rng.normal(0, 0.5, n)
    ghi = np.clip(600 * np.sin(np.pi * (tod - 0.3) / 0.45), 0, None)
    parts = []

    def meter(mid, kind, p, pv=False):
        parts.append(pd.DataFrame({"time": time, "id": mid, "kind": kind, "p_kw": p, "pv_home": pv}))

    homes = {}
    for k, h in enumerate(("SFH3", "SFH4", "SFH5")):
        hh = 0.5 + 0.3 * np.sin(2 * np.pi * (tod - 0.7)) ** 2 + rng.normal(0, 0.05, n)
        hp = np.clip(1.5 - 0.2 * temp + rng.normal(0, 0.2, n), 0, None)
        if h == "SFH5":
            hp[::2] = np.nan                    # heat pump 50 % metered: the home fails the coverage rule
        meter(h, "home", hh, pv=k == 1)
        meter(f"{h}_HP", "heat_pump", hp, pv=k == 1)
        homes[h] = hh + np.nan_to_num(hp)
    tr = 20 + sum(homes.values()) + rng.normal(0, 0.5, n)
    tr[NAN_DAY * 96:(NAN_DAY + 1) * 96] = np.nan
    meter("TRANSFORMER", "transformer", tr)
    return pd.concat(parts, ignore_index=True), pd.DataFrame({"time": time, "temp_c": temp, "ghi_wm2": ghi})


def loader():
    loader.calls += 1
    return fake_wpuq()


loader.calls = 0


def write_config(path, **over):
    keys = {"study": '"wpuq_fake"', "source": '"wpuq"', "windows": '["tiny"]',
            "targets": '["transformer", "home_total", "home_household"]', "intervals_min": "[15]",
            "horizons_min": "[15, 1440]",
            "levels": "[0.95]", "models": "[" + ", ".join(f'"{m}"' for m in MODELS) + "]",
            "max_train_rows": "2000"}
    keys.update(over)
    path.write_text("".join(f"{k} = {v}\n" for k, v in keys.items() if v is not None), encoding="utf-8")
    return path


@pytest.fixture(scope="module")
def split_file(tmp_path_factory):
    path = tmp_path_factory.mktemp("split") / "split.toml"
    path.write_text(SPLIT, encoding="utf-8")
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(wpuq, "SPLIT_CONFIG", path)
        yield path


@pytest.fixture(scope="module")
def result(tmp_path_factory, split_file):
    root = tmp_path_factory.mktemp("wpuq_run")
    m = runner.run(write_config(root / "c.toml"), root / "out", wpuq_loader=loader)
    return m, root


def _possible(h):
    """Forecast times scored in the tiny test part: from its first step while t + h is still a test step."""
    return (TEST_DAYS[1] - TEST_DAYS[0] + 1) * 96 - h


def test_wpuq_run_end_to_end(result):
    m, root = result
    saved = json.loads((root / "out" / "wpuq_fake" / "metrics.json").read_text(encoding="utf-8"))
    assert saved["config"]["source"] == "wpuq" and (root / "out" / "wpuq_fake" / "README.md").is_file()
    card = m["dataset_cards"]["wpuq"]
    assert card["source_kind"] == "wpuq"
    assert card["windows"]["tiny"]["homes"] == ["SFH3", "SFH4"]               # SFH5 fails the coverage rule
    assert card["windows"]["tiny"]["excluded"] == {"2018": ["SFH5", "SFH5_HP"]}
    groups = {}
    for r in m["rows"]:
        groups.setdefault((r["target"], r["horizon_min"]), []).append(r)
    assert set(groups) == {(t, h) for t in ("transformer", "home_total", "home_household") for h in (15, 1440)}
    for (target, horizon), rows in groups.items():
        assert {r["model"] for r in rows} == set(MODELS)
        assert len({r["n_steps"] for r in rows}) == 1                        # every model on the common steps
        assert {r["n_series"] for r in rows} == {1 if target == "transformer" else 2}
        point = [r for r in rows if r["model"] == "gbm_point"]
        assert len(point) == 1 and point[0]["level"] == "point" and np.isfinite(point[0]["mae"])
        for r in rows:
            if target != "transformer" and r["level"] != "point":
                assert r["events"] == runner.NA_EVENTS_HOME               # peaks are scored on the transformer only
        for model in ("gbm_quantile_perfect_weather", "gbm_conformal_perfect_weather"):
            assert sorted(str(r["level"]) for r in rows if r["model"] == model) == ["0.95", "matched"]


def test_wpuq_fit_records_count_nan_steps(result):
    m, _ = result
    fits = {(f["target"], f["horizon_min"]): f for f in m["fits"]}
    rows = {(r["target"], r["horizon_min"]): r["n_steps"] for r in m["rows"] if r["model"] == "pwcf"}
    for (target, horizon), f in fits.items():
        h = horizon // 15
        k = 1 if target == "transformer" else 2
        assert f["steps_left_out"]["test"] == k * _possible(h) - rows[target, horizon]
        assert set(f["gbm_rows_dropped_nan"]) == {"train", "val", "test"}
        assert f["train_rows_used_perfect_weather"] > 0
    # the transformer's NaN test day is left out (as target, as lag, in the 24-h mean), never filled
    assert fits["transformer", 15]["gbm_rows_dropped_nan"]["test"] >= 2 * 96
    assert fits["home_total", 15]["gbm_rows_dropped_nan"]["test"] == 0


def test_wpuq_pwcf_forecasts_through_a_nan_day(tmp_path, split_file):
    """pwcf skips the NaN day (gap rule, >= 14 valid days of 28) instead of losing the next 28 days of forecasts."""
    cfg = write_config(tmp_path / "c.toml", targets='["transformer"]', horizons_min="[15]",
                       models='["persistence", "pwcf"]')
    m = runner.run(cfg, tmp_path / "out", wpuq_loader=loader)
    (row,) = [r for r in m["rows"] if r["model"] == "pwcf"]
    possible = _possible(1)
    # the NaN day's targets (96) and persistence inputs (96) and pwcf's last six values: about one day left out
    assert possible - 2 * 96 < row["n_steps"] <= possible - 96


def _transformer_series():
    meters, _ = fake_wpuq()
    return meters.loc[meters["id"] == "TRANSFORMER", "p_kw"].to_numpy()


def test_peak_limit_uses_validation_steps_only(split_file):
    """The event limit is the p99 of the transformer over the split's validation steps (spec Scores, Mohamed's
    decision 2026-12-14); editing test values (or train values) leaves it unchanged: no test value sets it."""
    w = wpuq_source.split_window("tiny")
    y = _transformer_series()
    val, test = w.steps("val", 15), w.steps("test", 15)
    limit = runner.peak_limit(y, w, 15)
    assert limit == pytest.approx(np.nanpercentile(y[val], runner.PEAK_PERCENTILE))
    edited = y.copy()
    edited[test] *= 100.0                         # test peaks far above every validation value
    assert runner.peak_limit(edited, w, 15) == limit
    edited = y.copy()
    edited[:val.start] *= 100.0                   # train values do not set it either
    assert runner.peak_limit(edited, w, 15) == limit
    edited = y.copy()                             # NaN validation steps are left out, never filled
    edited[val.start:val.start + 10] = np.nan
    assert runner.peak_limit(edited, w, 15) == pytest.approx(np.nanpercentile(y[val][10:], runner.PEAK_PERCENTILE))


def test_transformer_rows_and_point_forecast_share_the_validation_limit(result, split_file):
    m, _ = result
    w = wpuq_source.split_window("tiny")
    limit = runner.peak_limit(_transformer_series(), w, 15)
    fits = [f for f in m["fits"] if f["target"] == "transformer"]
    assert fits and all(f["peak_limit_kw"] == limit and f["limit_from"] == "validation" for f in fits)
    rows = [r for r in m["rows"] if r["target"] == "transformer"]
    scored = {r["model"] for r in rows if isinstance(r.get("events"), dict)}
    assert "gbm_point" in scored and set(MODELS) - {"persistence", "seasonal_week"} <= scored
    for r in rows:
        if isinstance(r.get("events"), dict):
            assert r["events"]["limit_kw"] == limit and r["events"]["limit_from"] == "validation"
            assert "false_alarms_per_week" in r["events"]
    point = next(r for r in rows if r["model"] == "gbm_point" and r["horizon_min"] == 15)
    assert point["events"]["events"] == next(r for r in rows if r["model"] == "pwcf" and r["horizon_min"] == 15)[
        "events"]["events"]                       # same truth, same limit, same common steps: same events
    for r in m["rows"]:
        if r["target"] != "transformer":
            assert "limit_kw" not in str(r.get("events"))


def test_home_rows_keep_per_home_scores_and_the_heatpump_comparison(result):
    m, _ = result
    for r in m["rows"]:
        if r["target"] in ("home_total", "home_household") and r["level"] != "point":
            homes = {e["series"] for e in r["per_series"]}
            assert homes == {"SFH3", "SFH4"}
            alls = [e for e in r["per_series"] if e["part"] == "all"]
            assert sum(e["n_steps"] for e in alls) == r["n_steps"]
            for e in alls:
                assert e["skill"] == pytest.approx(1 - e["pinball"] / e["persistence_pinball"])
    hp = m["heatpump"]
    assert hp and {c["model"] for c in hp} == {"gbm_quantile", "gbm_conformal", "pwcf"}
    assert all(c["n_homes"] <= 2 for c in hp)
    assert {c["part"] for c in hp} == {"all", "winter", "rest"}


def test_wpuq_report_tables_and_labels(result):
    m, root = result
    text = (root / "out" / "wpuq_fake" / "README.md").read_text(encoding="utf-8")
    peaks = text.split("## Peak events", 1)[1].split("\n## ", 1)[0]
    point = [ln for ln in peaks.splitlines() if "| gbm_point |" in ln]
    assert len(point) == 2                         # one per horizon, next to the bounds
    assert "(upper bound)" in text and "beyond definition" in text
    for name in ("calibration.png", "peak_week.png", "heatpump_skill.png"):
        assert (root / "out" / "wpuq_fake" / name).stat().st_size > 0
    # three numbers of the peak-event and heat-pump tables, each a value of metrics.json
    row = next(r for r in m["rows"] if r["model"] == "gbm_point" and r["horizon_min"] == 15)
    ev = row["events"]
    line = next(ln for ln in point if ln.startswith("| tiny | 15 |"))
    assert f"| {ev['limit_kw']:.4g} |" in line and f"| {ev['false_alarms_per_week']:.4g} |" in line
    c = next(c for c in m["heatpump"] if c["metric"] == "skill" and c["part"] == "all")
    assert f"{c['median_difference']:.4g}" in text.split("## Heat pumps", 1)[1]


@pytest.mark.parametrize("over, message", [
    ({"intervals_min": "[15, 60]"}, "15 min only"),
    ({"models": '["pwcf", "slot_extreme_28d_daytype"]'}, "slot_extreme_28d_daytype"),
    ({"windows": '["nosuch"]'}, "nosuch"),
    ({"datasets": '["rural3-ev00-s0"]'}, "datasets"),
    ({"targets": '["v_upper"]'}, "unknown targets"),
    ({"source": '"elsewhere"'}, "source"),
])
def test_wpuq_config_refusals(tmp_path, split_file, over, message):
    cfg = write_config(tmp_path / "c.toml", **over)
    with pytest.raises(runner.ConfigError, match=message):
        runner.run(cfg, tmp_path / "out", wpuq_loader=loader)
    assert not (tmp_path / "out").exists()


def test_perfect_weather_models_are_refused_on_simbench(tmp_path):
    cfg = write_config(tmp_path / "c.toml", source=None, datasets='["rural3-ev00-s0"]', windows='["winter"]',
                       targets='["trafo_loading"]', models='["pwcf", "gbm_conformal_perfect_weather"]')
    with pytest.raises(runner.ConfigError, match="perfect_weather"):
        runner.load_config(cfg)


def test_wpuq_report_is_readme_and_home_rows_show_no_event_text(result):
    """README.md (spec Outputs); home-target rows show - in the event columns, explained by one footnote; no long
    text repeats across table cells."""
    _, root = result
    out = root / "out" / "wpuq_fake"
    assert not (out / "report.md").exists()
    text = (out / "README.md").read_text(encoding="utf-8")
    assert text.count("peak events are scored on the transformer only") == 1
    cells = [c.strip() for ln in text.splitlines() if ln.startswith("|") for c in ln.strip("|").split("|")]
    assert not [c for c in set(cells) if c.startswith("n/a (") and len(c) > 20 and cells.count(c) > 1]
    window = text.split("## Window tiny", 1)[1].split("\n## ", 1)[0]
    home = next(ln for ln in window.splitlines() if ln.startswith("| home_total | 15 | 15 | pwcf | matched |"))
    cols = [c.strip() for c in home.strip("|").split("|")]
    assert cols[12:21] == ["-"] * 9


def test_relative_margin_is_equal_when_total_is_twice_household():
    """Heat-pump margin relative to the home's train-period mean: total = 2 x household exactly gives the same
    relative margin (difference 0) while the kW margin doubles."""
    rng = np.random.default_rng(0)
    n, spd = 40 * 96, 96
    w = wpuq_source.SplitWindow("syn", {"train": (wpuq_source.ORIGIN, wpuq_source.ORIGIN + pd.Timedelta(days=19)),
                                        "validation": (wpuq_source.ORIGIN + pd.Timedelta(days=20),
                                                       wpuq_source.ORIGIN + pd.Timedelta(days=29)),
                                        "test": (wpuq_source.ORIGIN + pd.Timedelta(days=30),
                                                 wpuq_source.ORIGIN + pd.Timedelta(days=39))})
    household = np.vstack([0.5 + k * 0.3 + 0.2 * rng.random(n) for k in range(4)])
    tm = np.zeros((4, n), bool)
    tm[:, w.steps("test", 15)] = True
    winter = np.zeros(n, bool)
    winter[::2] = True
    rows = []
    for target, Y in (("home_household", household), ("home_total", 2.0 * household)):
        p = runner._Prep(target, 15, 15, 1, "upper", "wpuq", [("wpuq", f"SFH{k + 3}") for k in range(4)], Y,
                         {}, {}, {}, Y, None, winter)
        bound, persist = 1.3 * Y, np.roll(Y, 1, axis=1)
        mean = np.nanmean(Y[:, w.steps("train", 15)], axis=1)
        rows.append({"target": target, "horizon_min": 15, "interval_min": 15, "window": "syn",
                     "model": "pwcf", "level": "matched",
                     "per_series": runner._per_series(p, bound, persist, tm, 0.98, mean)})
    out = {(c["metric"], c["part"]): c for c in heatpump.compare(rows)}
    rel, kw = out["relative_margin", "all"], out["margin", "all"]
    assert rel["n_homes"] == 4 and rel["median_difference"] == pytest.approx(0.0, abs=1e-12)
    assert kw["median_difference"] > 0                     # the kW margin doubles with the load
    e = rows[0]["per_series"][0]
    assert e["relative_margin"] == pytest.approx(e["margin"] / e["train_mean"])


def _edited_loader(edit):
    """A loader returning the fake build after `edit(meters, weather)` (in place)."""
    def load():
        meters, weather = fake_wpuq()
        edit(meters, weather)
        return meters, weather
    return load


def _day(frame, day, hours=(0, 24)):
    t0 = wpuq_source.ORIGIN + pd.Timedelta(days=day)
    return (frame["time"] >= t0 + pd.Timedelta(hours=hours[0])) & (frame["time"] < t0 + pd.Timedelta(hours=hours[1]))


def _row_key(r):
    return r["target"], r["horizon_min"], r["window"], r["model"], str(r["level"])


HP_NAN_DAY = 70          # a test day on which SFH3's heat pump has no values


def test_heatpump_pair_is_scored_on_the_same_steps(tmp_path, split_file):
    """home_total is NaN wherever the heat pump is; home_household is not. Both targets of a home are scored on the
    intersection of their steps for the heat-pump comparison: equal n_steps per home, the household excludes the
    heat pump's NaN day; the household's headline row keeps its own steps."""
    def edit(meters, _):
        meters.loc[(meters["id"] == "SFH3_HP") & _day(meters, HP_NAN_DAY), "p_kw"] = np.nan

    cfg = write_config(tmp_path / "c.toml", targets='["home_total", "home_household"]', horizons_min="[15]",
                       models='["persistence", "pwcf", "gbm_quantile", "gbm_conformal"]')
    m = runner.run(cfg, tmp_path / "out", wpuq_loader=_edited_loader(edit))
    rows = {_row_key(r)[1:]: {} for r in m["rows"] if "per_series" in r}
    for r in m["rows"]:
        if "per_series" in r:
            rows[_row_key(r)[1:]][r["target"]] = r
    assert rows and all(len(pair) == 2 for pair in rows.values())
    for pair in rows.values():
        n = {t: {(e["series"], e["part"]): e["n_steps"] for e in r["per_series"]} for t, r in pair.items()}
        assert n["home_total"] == n["home_household"]                     # same forecast times per home and part
        assert n["home_household"]["SFH3", "all"] <= _possible(1) - 96     # the heat pump's NaN day is left out
        assert n["home_household"]["SFH4", "all"] > n["home_household"]["SFH3", "all"]
        hh = pair["home_household"]
        assert hh["n_steps"] > sum(e["n_steps"] for e in hh["per_series"] if e["part"] == "all")
    for c in m["heatpump"]:
        if c["part"] == "all" and c["n_homes"]:
            assert c["n_steps"] == sum(v for (s, part), v in n["home_total"].items() if part == "all")


def test_perfect_weather_models_leave_headline_rows_unchanged(tmp_path, split_file):
    """A weather gap in the test part: the *_perfect_weather models (weather at t + h) lose other forecast times than
    the past-only models. Headline rows are identical with and without them; they are scored on their own steps
    within the common ones and record that n."""
    def edit(_, weather):
        weather.loc[_day(weather, 72, (10, 14)), "temp_c"] = np.nan

    def run(models, sub):
        cfg = write_config(tmp_path / f"{sub}.toml", targets='["transformer", "home_total"]',
                           models="[" + ", ".join(f'"{x}"' for x in models) + "]")
        return runner.run(cfg, tmp_path / sub, wpuq_loader=_edited_loader(edit))

    perfect = set(runner.GBM_PERFECT)
    with_pw = run(MODELS, "with")
    without = run([x for x in MODELS if x not in perfect], "without")
    a = {_row_key(r): r for r in with_pw["rows"] if r["model"] not in perfect}
    b = {_row_key(r): r for r in without["rows"]}
    assert a.keys() == b.keys() and a == b
    for r in with_pw["rows"]:
        if r["model"] in perfect:
            head = a[r["target"], r["horizon_min"], r["window"], "pwcf", "matched"]
            assert 0 < r["n_steps"] < head["n_steps"]                     # own steps within the common ones


def test_test_day_values_do_not_move_offsets_or_the_matched_level(tmp_path, split_file):
    """Scaling every test-day value by 100 leaves each row's offset and matched success identical: nothing is fitted,
    calibrated or level-matched on test days."""
    def edit(meters, _):
        test = _day(meters, TEST_DAYS[0], (0, 24 * (TEST_DAYS[1] - TEST_DAYS[0] + 1)))
        meters.loc[test, "p_kw"] *= 100.0

    runs = [runner.run(write_config(tmp_path / f"{sub}.toml"), tmp_path / sub, wpuq_loader=ld)
            for sub, ld in (("plain", loader), ("scaled", _edited_loader(edit)))]
    plain, scaled = ({_row_key(r): (r.get("offset"), r.get("matched_success")) for r in m["rows"]} for m in runs)
    assert plain == scaled
    assert any(isinstance(v[0], float) for v in plain.values()) and any(v[1] for v in plain.values())
    assert [r["success"] for r in runs[0]["rows"] if r["level"] != "point"] != \
        [r["success"] for r in runs[1]["rows"] if r["level"] != "point"]     # the test scores did change


def test_wpuq_report_labels_matched_skill_and_home_selection(result):
    _, root = result
    text = (root / "out" / "wpuq_fake" / "README.md").read_text(encoding="utf-8")
    hp = text.split("## Heat pumps", 1)[1].split("\n## ", 1)[0]
    assert "each target at its own matched level" in hp and "0.98" in hp
    matched_skill = [ln for ln in hp.splitlines() if ln.startswith("|") and "| skill |" in ln and "matched" in ln]
    assert matched_skill and all("| matched* |" in ln for ln in matched_skill)
    assert "| n effective |" in hp
    assert "including the days of the last year after the test ends" in text.split("## Verdict", 1)[0]
