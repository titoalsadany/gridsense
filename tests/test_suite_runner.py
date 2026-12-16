import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

from forecast_fakes import DAYS, MODELS, SPIKE_DAY, fake_dataset, fake_loader, write_config
from gridsense.recipe import parse_id
from gridsense.suite.pwcf import day_types, pwcf, slot_extreme_28d
from gridsense.suite import runner, scoring
from gridsense.suite.targets import targets_from_dataset


@pytest.fixture(scope="module")
def result(tmp_path_factory):
    root = tmp_path_factory.mktemp("runner")
    cfg = write_config(root / "c.toml")
    return runner.run(cfg, root / "out", loader=fake_loader()), root


def _groups(rows):
    out = {}
    for r in rows:
        out.setdefault((r["target"], r["horizon_min"], r["interval_min"], r["window"]), []).append(r)
    return out


@pytest.mark.parametrize("windows", [
    "[override_windows.bad]\ntrain = [0, 41]\nval = [42, 52]\ntest = [49, 59]\n",   # validation overlaps test
    "[override_windows.bad]\ntrain = [0, 50]\nval = [42, 48]\ntest = [49, 59]\n",   # training overlaps test
])
def test_refuses_calibration_on_test_days(tmp_path, windows):
    cfg = write_config(tmp_path / "c.toml", windows='["bad"]', override_windows=windows,
                       targets='["trafo_loading"]', intervals_min="[15]", horizons_min="[15]",
                       models='["pwcf", "gbm_conformal"]', generalisation="[]")
    with pytest.raises(ValueError, match="'bad'"):
        runner.run(cfg, tmp_path / "out", loader=fake_loader())
    assert not (tmp_path / "out").exists()


def test_missing_dataset_is_an_error(tmp_path):
    cfg = write_config(tmp_path / "c.toml")
    load = fake_loader(missing={"fake_two"})
    with pytest.raises(FileNotFoundError) as info:
        runner.run(cfg, tmp_path / "out", loader=load)
    assert "fake_two" in str(info.value) and "gridsense data build" in str(info.value)
    assert not (tmp_path / "out" / "fake_study").exists()
    assert all(build is False for _, build in load.calls)   # never builds a missing dataset on its own


def test_horizon_never_scores_past_window_end(result):
    m, _ = result
    for r in m["rows"]:
        spd = 1440 // r["interval_min"]
        h = r["horizon_min"] // r["interval_min"]
        n_series = 2 if r["target"] == "trafo_loading" else 5   # 1 transformer per dataset; 3 + 2 feeders
        # forecast times from the first test step while the target time t + h is still a test step; the fake has
        # too few weekend days for the day-type PWCF, so the common steps are the weekday targets
        t = np.arange(49 * spd, 60 * spd - h)
        weekday_targets = int((day_types(DAYS * spd, spd)[t + h] == 0).sum())
        assert r["n_steps"] == n_series * weekday_targets, r
        if r["level"] == "point":
            assert r["mae"] < 100, r   # values from day SPIKE_DAY on are 1000: never read as truth
        else:
            assert r["margin"] < 100, r
    assert SPIKE_DAY == 60


def test_models_scored_on_common_steps(result):
    m, _ = result
    groups = _groups(m["rows"])
    assert len(groups) == 2 * 2 + 2 * 1   # 15 min: 15 min and 24 h horizons; 60 min: 24 h only
    for key, rows in groups.items():
        assert len({r["n_steps"] for r in rows}) == 1, key
        assert {r["model"] for r in rows} == set(MODELS), key
        assert sum(r["model"] == "pwcf" for r in rows) == 1, key
        for model in ("gbm_quantile", "gbm_conformal", "pwcf_conformal", "slot_extreme_28d_conformal",
                      "slot_extreme_28d_daytype_conformal"):
            assert sorted(str(r["level"]) for r in rows if r["model"] == model) == ["0.95", "0.98", "matched"]
        for model in ("pwcf", "slot_extreme_28d", "slot_extreme_28d_daytype"):   # raw rules: one unshifted row
            (row,) = [r for r in rows if r["model"] == model]
            assert row["level"] == "matched" and row["offset"] is None, row
        for model in ("persistence", "seasonal_week"):
            (row,) = [r for r in rows if r["model"] == model]
            assert row["level"] == "point" and row["mae"] >= 0 and row["rmse"] >= row["mae"]


def test_event_split_sums_and_scoring_gets_the_row_step_length(result, tmp_path, monkeypatch):
    m, _ = result
    for r in m["rows"]:
        ev = r.get("events")
        if isinstance(ev, dict):
            assert ev["events_early"] + ev["events_late"] + ev["events_missed"] + ev["events_onset_unknown"] == ev["events"], r
            assert ev["events_early"] + ev["events_late"] == ev["events_warned"], r
    # the fake never crosses a limit, so check the step length handed to the scoring itself
    calls, real = [], scoring.events

    def spy(truth, bound, limit, direction, horizon_steps, step_min):
        calls.append((horizon_steps, step_min))
        return real(truth, bound, limit, direction, horizon_steps, step_min)

    monkeypatch.setattr(runner.scoring, "events", spy)
    runner.run(write_config(tmp_path / "c.toml", generalisation="[]"), tmp_path / "out", loader=fake_loader())
    assert {c[1] for c in calls} == {15, 60}
    assert {h * step for h, step in calls} == {15, 1440}   # horizon steps x step length = the horizon in minutes


def test_generalisation_drops_unmatched_feeders(result):
    m, _ = result
    gen = m["generalisation"]
    assert gen and all(g["train"] == "fake3" and g["test"] == "fake_two" for g in gen)
    for g in gen:
        if g["target"] == "v_upper":
            assert g["dropped_feeders"] == 1 and g["feeders_scored"] == ["0", "1"]
        else:
            assert g["dropped_feeders"] == 0 and g["feeders_scored"] == ["trafo"]
        assert g["n_steps"] > 0 and 0 <= g["success"] <= 1 and 0 <= g["reference_success"] <= 1
        assert "reference_margin" in g and not any(k.startswith("pwcf_") for k in g)


def test_metrics_has_hashes_and_verdict(result):
    m, root = result
    on_disk = json.loads((root / "out" / "fake_study" / "metrics.json").read_text(encoding="utf-8"))
    assert on_disk["config_hash"] == m["config_hash"]
    canonical = json.dumps(on_disk["config"], sort_keys=True).encode()
    assert on_disk["config_hash"] == hashlib.sha256(canonical).hexdigest()
    assert on_disk["config"]["study"] == "fake_study"
    assert on_disk["dataset_cards"]["fake3"] == {
        "source_kind": "gridform",
        "signals": {n: f"hash-fake3-{n}" for n in ("vm_pu", "feeder_max_line_loading_pct", "trafo_loading_pct")}}
    keys = {"|".join(map(str, k)) for k in _groups(on_disk["rows"])}
    assert set(on_disk["verdict"]) == keys
    for v in on_disk["verdict"].values():
        assert set(v) == {"reference_success", "reference_margin", "winners", "statement"}
    assert all(v["statement"].endswith(" pwcf") for v in on_disk["verdict"].values())
    assert on_disk["runtime_s"] > 0
    fit = on_disk["fits"][0]
    assert fit["train_rows_used"] <= 4000 < fit["train_rows_available"]
    assert 0 < fit["reference_validation_success"] <= 1 and "pwcf_validation_success" not in fit
    matched = [r for r in on_disk["rows"] if r["level"] == "matched" and r["model"] != "pwcf"]
    assert matched and all(isinstance(r["feeder_wins"], int) for r in matched)
    assert {r["model"] for r in matched} >= {"slot_extreme_28d", "slot_extreme_28d_daytype",
                                             "slot_extreme_28d_conformal", "slot_extreme_28d_daytype_conformal"}
    refs = [r for r in on_disk["rows"] if r["model"] == "pwcf"]
    assert refs and all(r["feeder_wins"] is None for r in refs)   # never compared with itself


def test_calibration_ignores_test_window(tmp_path):
    """Offsets and the matched level come from validation only: changing the test days changes none of them."""
    cfg = write_config(tmp_path / "c.toml", targets='["v_upper"]', intervals_min="[15]", horizons_min="[60]",
                       generalisation="[]")
    a = runner.run(cfg, tmp_path / "a", loader=fake_loader())
    b = runner.run(cfg, tmp_path / "b", loader=fake_loader(test_shift=0.05))
    calib = [(r["model"], r["level"], r.get("offset"), r.get("matched_success")) for r in a["rows"]]
    assert calib == [(r["model"], r["level"], r.get("offset"), r.get("matched_success")) for r in b["rows"]]
    assert any(r.get("offset") is not None for r in a["rows"])
    assert [r.get("success") for r in a["rows"]] != [r.get("success") for r in b["rows"]]   # the test days did change


def test_default_config_is_valid():
    cfg, windows = runner.load_config(Path(__file__).parents[1] / "configs" / "forecast" / "benchmarks.toml")
    assert cfg["study"] == "benchmarks_leaderboard" and len(cfg["datasets"]) == 6
    for dataset_id in cfg["datasets"]:
        parse_id(dataset_id)
    assert [w.name for w in windows] == ["winter", "summer"] and "override_windows" not in cfg
    assert all(d.endswith("-ev00-s0") for d in cfg["datasets"])   # no external EV fleet (spec 2026-12-14)
    assert len(cfg["generalisation"]) == 4
    assert all(a in cfg["datasets"] and b in cfg["datasets"] for a, b in cfg["generalisation"])


def _spy_fits(monkeypatch):
    """Record every fit_gbm call; the pooled design's target is replaced by its target time t + h, so the
    training rows of each fit can be read straight off `y`."""
    fits, real_design, real_train = [], runner.pooled_design, runner._train_rows

    def design(series, meta, h, spd):
        X, yt, key, t = real_design(series, meta, h, spd)
        return X, (t + h).astype(float), key, t

    def spy_fit(X, y, *args, **kw):
        fits.append(np.array(y))
        return real_fit(X, y, *args, **kw)

    def spy_train(p, ids, *args, **kw):
        fits.append(("ids", list(ids)))
        return real_train(p, ids, *args, **kw)

    real_fit = runner.fit_gbm
    monkeypatch.setattr(runner, "pooled_design", design)
    monkeypatch.setattr(runner, "fit_gbm", spy_fit)
    monkeypatch.setattr(runner, "_train_rows", spy_train)
    return fits


@pytest.mark.parametrize("interval, horizons", [(15, "[15, 1440]"), (60, "[60, 1440]")])
def test_training_rows_end_before_validation(tmp_path, monkeypatch, interval, horizons):
    """Every training row's target time t + h lies before the validation start (1 step and 1 day ahead)."""
    cfg = write_config(tmp_path / "c.toml", targets='["v_upper"]', intervals_min=f"[{interval}]",
                       horizons_min=horizons, models='["pwcf", "gbm_conformal"]',
                       generalisation="[]", max_train_rows="1000000")
    fits = _spy_fits(monkeypatch)
    runner.run(cfg, tmp_path / "out", loader=fake_loader())
    val0 = 42 * (1440 // interval)   # the short window's validation start, in steps of the interval
    ys = [f for f in fits if not isinstance(f, tuple)]
    assert len(ys) == 2   # one point fit per horizon
    for y in ys:
        assert y.max() == val0 - 1   # all rows up to the last target before validation, none beyond


def test_generalisation_never_refits_on_the_test_dataset(tmp_path, monkeypatch):
    cfg = write_config(tmp_path / "c.toml", targets='["v_upper"]', intervals_min="[15]", horizons_min="[15, 1440]",
                       models='["pwcf"]', generalisation='[["fake3", "fake_two"]]')
    fits = _spy_fits(monkeypatch)
    m = runner.run(cfg, tmp_path / "out", loader=fake_loader())
    assert m["generalisation"]
    sources = [f[1] for f in fits if isinstance(f, tuple)]
    assert sources == [["fake3"], ["fake3"]]   # one fit per group, on the train dataset alone
    assert sum(not isinstance(f, tuple) for f in fits) == 2


TINY_VAL = "[override_windows.tiny]\ntrain = [0, 41]\nval = [42, 43]\ntest = [44, 59]\n"


def test_infinite_offset_is_not_a_perfect_row(tmp_path):
    cfg = write_config(tmp_path / "c.toml", windows='["tiny"]', override_windows=TINY_VAL, datasets='["fake3"]',
                       targets='["trafo_loading"]', intervals_min="[60]", horizons_min="[60]", levels="[0.98, 0.95]",
                       models='["pwcf", "pwcf_conformal"]', generalisation="[]")
    m = runner.run(cfg, tmp_path / "out", loader=fake_loader())
    text = (tmp_path / "out" / "fake_study" / "metrics.json").read_text(encoding="utf-8")
    assert "Infinity" not in text and "NaN" not in text
    json.loads(text, parse_constant=lambda c: pytest.fail(c))
    na = "n/a (offset infinite: too few validation residuals)"
    rows = {str(r["level"]): r for r in m["rows"] if r["model"] == "pwcf_conformal"}
    assert rows["0.98"]["success"] == na and rows["0.98"]["margin"] == na and rows["0.98"]["offset"] == na
    assert isinstance(rows["0.95"]["success"], float)   # 47 validation residuals still cover the 0.95 level
    assert isinstance(rows["matched"]["success"], float) and isinstance(rows["matched"]["margin"], float)


def _renamed_feeders(base_loader, test_nan=False):
    """Loader whose "fake_two" has feeders 10 and 11 (none shared with "fake3"), or all NaN on the test days."""
    def load(dataset_id, **kw):
        ds = base_loader(dataset_id, **kw)
        if dataset_id == "fake_two":
            if test_nan:
                ds.signals["vm_pu"].iloc[49 * 96:60 * 96, :] = np.nan
            else:
                ds.elements["buses"]["feeder"] = ds.elements["buses"]["feeder"].map(lambda f: f + 10 if f >= 0 else f)
        return ds
    return load


@pytest.mark.parametrize("test_nan, reason", [(False, "no matched feeders"), (True, "no common steps")])
def test_skipped_generalisation_pair_is_recorded(tmp_path, test_nan, reason):
    cfg = write_config(tmp_path / "c.toml", targets='["v_upper"]', intervals_min="[15]", horizons_min="[60]",
                       models='["pwcf"]', generalisation='[["fake3", "fake_two"]]')
    m = runner.run(cfg, tmp_path / "out", loader=_renamed_feeders(fake_loader(), test_nan))
    (g,) = m["generalisation"]
    assert g["skipped"] == reason and g["train"] == "fake3" and g["test"] == "fake_two"
    assert g["target"] == "v_upper" and g["window"] == "short" and "success" not in g


@pytest.mark.parametrize("name", ["winter", "summer"])
def test_override_may_not_reuse_a_builtin_window_name(tmp_path, name):
    cfg = write_config(tmp_path / "c.toml", windows=f'["{name}"]',
                       override_windows=f"[override_windows.{name}]\ntrain = [0, 41]\nval = [42, 48]\n"
                                        "test = [49, 59]\n")
    with pytest.raises(ValueError, match=name):
        runner.run(cfg, tmp_path / "out", loader=fake_loader())
    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize("model, daytype", [("slot_extreme_28d", False), ("slot_extreme_28d_daytype", True)])
def test_raw_rows_score_her_rule_and_the_slot_rules(tmp_path, model, daytype):
    """pwcf (the reference) and each raw slot rule are scored unshifted on the group's common test steps."""
    cfg = write_config(tmp_path / "c.toml", datasets='["fake3"]', targets='["trafo_loading"]', intervals_min="[15]",
                       horizons_min="[60]", models=f'["pwcf", "{model}"]', generalisation="[]")
    m = runner.run(cfg, tmp_path / "out", loader=fake_loader())
    (raw,) = [r for r in m["rows"] if r["model"] == model]
    (ref,) = [r for r in m["rows"] if r["model"] == "pwcf"]
    y = targets_from_dataset(fake_dataset("fake3"), 15)["trafo_loading"].iloc[:, 0].to_numpy(dtype=float)
    spd, h, n = 96, 4, len(y)
    truth = np.full(n, np.nan)
    truth[:n - h] = y[h:]
    bound = slot_extreme_28d(y, h, spd, "upper", 28, day_types(n, spd) if daytype else None)
    her = pwcf(y, h, spd, "upper", 28)
    t = np.arange(n)
    tm = (t >= 49 * spd) & (t + h < 60 * spd) & np.isfinite(truth) & np.isfinite(bound) & np.isfinite(her)
    for row, b in ((raw, bound), (ref, her)):
        assert row["level"] == "matched" and row["offset"] is None and row["n_steps"] == int(tm.sum())
        assert row["success"] == scoring.success_rate(truth[tm], b[tm], "upper")
        assert row["margin"] == scoring.mean_margin(truth[tm], b[tm], "upper")
    assert raw["margin"] != ref["margin"]   # a different bound from the reference's
    assert isinstance(raw["feeder_wins"], int) and ref["feeder_wins"] is None
    v = m["verdict"]["trafo_loading|60|15|short"]
    won = raw["success"] >= ref["success"] and raw["margin"] < ref["margin"]
    assert (model in v["winners"]) == won   # judged as a candidate


def test_config_refuses_an_external_fleet_on_a_future_grid(tmp_path):
    """A refused dataset id in the config stops the run before any dataset is loaded, even if it is on disk."""
    cfg = write_config(tmp_path / "c.toml", datasets='["fake3", "rural3_2034-ev50-s0"]', generalisation="[]")
    load = fake_loader()
    with pytest.raises(runner.ConfigError, match=r"rural3_2034-ev50-s0.*only allowed on base grids"):
        runner.run(cfg, tmp_path / "out", loader=load)
    assert load.calls == [] and not (tmp_path / "out").exists()


def test_config_must_include_the_reference(tmp_path):
    cfg = write_config(tmp_path / "c.toml", models='["slot_extreme_28d", "gbm_conformal"]', generalisation="[]")
    with pytest.raises(runner.ConfigError, match="must include pwcf"):
        runner.run(cfg, tmp_path / "out", loader=fake_loader())
    assert not (tmp_path / "out").exists()


def test_failed_serialisation_leaves_no_folder(tmp_path, monkeypatch):
    cfg = write_config(tmp_path / "c.toml", targets='["v_upper"]', intervals_min="[15]", horizons_min="[60]",
                       models='["pwcf"]', generalisation="[]")
    real = scoring.verdict

    def nan_verdict(rows):
        out = real(rows)
        next(iter(out.values()))["reference_margin"] = float("nan")
        return out

    monkeypatch.setattr(scoring, "verdict", nan_verdict)
    with pytest.raises(ValueError):
        runner.run(cfg, tmp_path / "out", loader=fake_loader())
    assert not (tmp_path / "out").exists()
