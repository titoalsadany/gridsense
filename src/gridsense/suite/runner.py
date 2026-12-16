"""Forecast runner: ties targets, PWCF, models and scoring to a TOML config; writes <out_root>/<study>/metrics.json.

Per (interval, horizon, target, window): fit on train, calibrate offsets and the matched level on validation,
score on test. Every array is indexed by the forecast time t (step 0 = 00:00 on 1 Jan 2016) and forecasts the
target time s = t + h. A row trains only if s < validation start, calibrates only if t >= validation start and
s < test start, and is scored only if t >= test start and s <= the last test step: so a horizon never reads truth
past its window, and nothing is fitted, calibrated or level-matched on test days.

`source = "wpuq"` runs the same harness on the measured WPuQ build (spec 2026-12-14-district-wpuq-forecasting.md):
windows are split names from configs/wpuq/split.toml, step 0 is 00:00 UTC on 1 Jan 2018, 15-min interval only,
pwcf and slot_extreme_28d skip NaN days (fewer than `PWCF_MIN_DAYS` valid days: no forecast), and the GBM design
adds past-only weather (`*_perfect_weather`: weather at the target time, a labelled upper bound).
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import time
import tomllib
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from gridsense import datasets, wpuq
from gridsense.recipe import refuse_id
from gridsense.suite import heatpump, report, scoring, wpuq_source
from gridsense.suite.models import (apply_offset, conformal_offset, fit_gbm, offset_for_success, persistence,
                                    pooled_design, seasonal_week)
from gridsense.suite.pwcf import day_types, pwcf, slot_extreme_28d
from gridsense.suite.targets import LIMITS, TARGETS, WINDOWS, Window, targets_from_dataset

MODELS = ("persistence", "seasonal_week", "pwcf", "slot_extreme_28d", "slot_extreme_28d_daytype", "gbm_quantile",
          "gbm_conformal", "pwcf_conformal", "slot_extreme_28d_conformal", "slot_extreme_28d_daytype_conformal",
          "gbm_point", "gbm_quantile_perfect_weather", "gbm_conformal_perfect_weather")
# point forecasts scored by MAE and RMSE (model -> base array name); gbm_point is the squared-error GBM
POINT = {"persistence": "persistence", "seasonal_week": "seasonal_week", "gbm_point": "gbm"}
# raw rules scored unshifted, one "matched" row per group (model -> base array name); "reference" is the verdict's
RAW_MODELS = {"pwcf": "reference", "slot_extreme_28d": "slot_extreme",
              "slot_extreme_28d_daytype": "slot_extreme_daytype"}
# bound = base forecast + an offset fitted on validation residuals (model -> base array name)
OFFSET_MODELS = {"pwcf_conformal": "reference", "slot_extreme_28d_conformal": "slot_extreme",
                 "slot_extreme_28d_daytype_conformal": "slot_extreme_daytype", "gbm_conformal": "gbm",
                 "gbm_conformal_perfect_weather": "gbm_perfect_weather"}
# quantile GBMs, one fit per level (model -> suffix of the base arrays q<level><suffix>)
QUANTILE_MODELS = {"gbm_quantile": "", "gbm_quantile_perfect_weather": "_perfect_weather"}
GBM_PAST = ("gbm_point", "gbm_quantile", "gbm_conformal")
GBM_PERFECT = ("gbm_quantile_perfect_weather", "gbm_conformal_perfect_weather")
PERFECT = "_perfect_weather"   # suffix of the perfect-weather arrays: left out of the common steps (a sensitivity)
HOME_PAIR = ("home_total", "home_household")   # the heat-pump comparison scores both on the same steps per home
SOURCES = ("simbench", "wpuq")
NA_EVENTS_HOME = "n/a (peak events are scored on the transformer only)"
PEAK_PERCENTILE = 99     # WPuQ peak event: transformer above its validation-period p99 (spec, call 2)
PEAK_LIMIT_FROM = "validation"   # the split part that sets the peak limit (Mohamed 2026-12-14; was train)
PEAK_TARGET = "transformer"
WINTER_MONTHS = (12, 1, 2)   # local time of the target step
CRPS_LEVELS = tuple(round(0.05 * k, 2) for k in range(1, 20))
PWCF_DAYS = 28
MAX_TRAIN_ROWS = 200_000
NA_INFINITE = "n/a (offset infinite: too few validation residuals)"
REQUIRED = ("study", "datasets", "windows", "targets", "intervals_min", "horizons_min", "levels", "models")
WPUQ_REFUSED_KEYS = ("datasets", "generalisation", "override_windows")


class ConfigError(ValueError):
    """A config the runner refuses (unknown names, or a window whose test days would be touched)."""


def load_config(config_path: str | Path) -> tuple[dict, list[Window]]:
    cfg = tomllib.loads(Path(config_path).read_text(encoding="utf-8"))
    source = cfg.get("source", "simbench")
    if source not in SOURCES:
        raise ConfigError(f"unknown source {source!r}; known: {', '.join(SOURCES)}")
    wp = source == "wpuq"
    missing = [k for k in REQUIRED if k not in cfg and not (wp and k == "datasets")]
    if missing:
        raise ConfigError(f"config lacks {', '.join(missing)}")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", str(cfg["study"])):
        raise ConfigError(f"study must be a plain folder name, got {cfg['study']!r}")
    for key, known in (("models", MODELS), ("targets", tuple(wpuq_source.TARGETS if wp else TARGETS))):
        unknown = sorted(set(cfg[key]) - set(known))
        if unknown:
            raise ConfigError(f"unknown {key}: {', '.join(unknown)}; known: {', '.join(known)}")
    if scoring.PWCF not in cfg["models"]:
        raise ConfigError(f"models must include {scoring.PWCF}: it is the verdict reference and sets the "
                          "matched level")
    for iv in cfg["intervals_min"]:
        if iv <= 0 or iv % 15 or 1440 % iv:
            raise ConfigError(f"interval {iv} min must be a multiple of 15 that divides a day")
    for hz in cfg["horizons_min"]:
        if hz < 15 or hz % 15 or hz > 7 * 1440:
            raise ConfigError(f"horizon {hz} min must be a multiple of 15 between 15 min and one week")
    if not all(0 < lv < 1 for lv in cfg["levels"]):
        raise ConfigError(f"levels must lie in (0, 1), got {cfg['levels']}")
    if wp:
        return cfg, _wpuq_windows(cfg)
    perfect = sorted(set(cfg["models"]) & set(GBM_PERFECT))
    if perfect:
        raise ConfigError(f"{', '.join(perfect)}: perfect_weather models need measured weather (source = \"wpuq\")")
    for ds_id in cfg["datasets"]:
        try:
            refuse_id(ds_id)
        except ValueError as exc:
            raise ConfigError(str(exc)) from exc
    for pair in cfg.get("generalisation", []):
        if len(pair) != 2 or not set(pair) <= set(cfg["datasets"]):
            raise ConfigError(f"generalisation pair {pair} must name two ids from datasets")
    reused = sorted(set(cfg.get("override_windows", {})) & set(WINDOWS))
    if reused:
        raise ConfigError(f"override_windows may not reuse the built-in window name(s) {', '.join(reused)}; "
                          "pick another name")
    over = {name: Window(name, tuple(w["train"]), tuple(w["val"]), tuple(w["test"]))
            for name, w in cfg.get("override_windows", {}).items()}
    windows = []
    for name in cfg["windows"]:
        if name not in over and name not in WINDOWS:
            raise ConfigError(f"unknown window {name!r}; known: {', '.join(WINDOWS)}")
        windows.append(_check_window(over.get(name) or WINDOWS[name]))
    return cfg, windows


def _wpuq_windows(cfg: dict) -> list:
    extra = [k for k in WPUQ_REFUSED_KEYS if k in cfg]
    if extra:
        raise ConfigError(f"source wpuq takes no {', '.join(extra)}: the data is the WPuQ build and the windows "
                          f"are split names from {wpuq.SPLIT_CONFIG.name}")
    if set(cfg["intervals_min"]) != {15}:
        raise ConfigError(f"source wpuq runs at 15 min only (intervals_min = [15]), got {cfg['intervals_min']}")
    daytype = [m for m in cfg["models"] if "daytype" in m]
    if daytype:
        raise ConfigError(f"source wpuq refuses {', '.join(daytype)}: its day types are the SimBench 2016 calendar")
    windows = []
    for name in cfg["windows"]:
        try:
            windows.append(wpuq_source.split_window(name))
        except (KeyError, ValueError) as exc:
            raise ConfigError(f"window {name!r}: {exc}") from exc
    return windows


def _check_window(w: Window) -> Window:
    (a0, a1), (v0, v1), (s0, s1) = w.train, w.val, w.test
    if not 0 <= a0 <= a1 < v0 <= v1 < s0 <= s1:
        raise ConfigError(f"window {w.name!r}: train days {a0}-{a1}, validation {v0}-{v1} and test {s0}-{s1} must "
                          "be chronological and disjoint; nothing may be fitted, calibrated or level-matched on "
                          "test days")
    return w


def run(config_path: str | Path, out_root: str | Path = "results", loader=datasets.load,
        wpuq_loader=wpuq.load) -> dict:
    t0 = time.perf_counter()
    cfg, windows = load_config(config_path)
    if cfg.get("source") == "wpuq":
        groups, cards = _load_wpuq(cfg, windows, wpuq_loader)
    else:
        data, cards = _load(cfg, loader)
        groups = [(data, windows)]
    rows, fits, gen, peak_week = [], [], [], None
    for interval in cfg["intervals_min"]:
        for horizon in [hz for hz in cfg["horizons_min"] if hz >= interval and hz % interval == 0]:
            cache = {}
            for target in cfg["targets"]:
                for gi, (data, group_windows) in enumerate(groups):
                    prep, pair = _prepare_paired(cache, gi, data, cfg, target, interval, horizon)
                    for w in group_windows:
                        r, f, g = _window(prep, cfg, w, pair)
                        rows += r
                        peak_week = f.pop("peak_week", None) or peak_week
                        fits.append(f)
                        gen += g
    result = {"config": cfg, "config_hash": hashlib.sha256(json.dumps(cfg, sort_keys=True).encode()).hexdigest(),
              "dataset_cards": cards, "rows": rows, "verdict": scoring.verdict(rows), "generalisation": gen,
              "fits": fits, **({"heatpump": heatpump.compare(rows), "peak_week": peak_week}
                               if cfg.get("source") == "wpuq" else {}),
              "max_train_rows": cfg.get("max_train_rows", MAX_TRAIN_ROWS),
              "runtime_s": round(time.perf_counter() - t0, 1)}
    text = json.dumps(result, indent=2, default=_json, allow_nan=False)   # before mkdir: a NaN leaves no folder
    out = Path(out_root) / cfg["study"]
    out.mkdir(parents=True, exist_ok=True)   # only now: a run that fails leaves no results folder
    (out / "metrics.json").write_text(text, encoding="utf-8")
    report.write(out, result)
    return result


def _load(cfg: dict, loader) -> tuple[dict, dict]:
    """Target series and pooled-model meta per dataset; never builds a missing dataset."""
    data, cards = {}, {}
    for ds_id in cfg["datasets"]:
        try:
            ds = loader(ds_id, build_missing=False)
        except (FileNotFoundError, datasets.BuildFailed) as exc:
            raise FileNotFoundError(f"dataset {ds_id} is not available ({exc}); build it first: "
                                    f"python -m gridsense data build {ds_id}") from exc
        cards[ds_id] = {"source_kind": ds.card["source_kind"],
                        "signals": {name: s["hash"] for name, s in ds.card["signals"].items()}}
        series = {}
        for iv in cfg["intervals_min"]:
            tg = targets_from_dataset(ds, iv)
            series[iv] = {name: tg[name] for name in cfg["targets"]}
        data[ds_id] = {"series": series, "meta": _meta(ds)}
    return data, cards


def _load_wpuq(cfg: dict, windows: list, loader) -> tuple[list, dict]:
    """One group per window: the WPuQ targets of the homes that pass the coverage rule in every year its split
    touches, the per-series meta (pv_home, series_code = home number, 0 for the transformer) and the weather on the
    same 15-min grid. Nothing is filled."""
    meters, weather = loader()
    index = wpuq_source.grid(meters)
    wide = wpuq_source.wide_p(meters, index)
    wx = weather.set_index("time").reindex(index)[["temp_c", "ghi_wm2"]].reset_index(drop=True)
    pv = meters.groupby("id", observed=True)["pv_home"].any()
    card = {"source_kind": "wpuq", "p_kw_hash": _hash(wide), "weather_hash": _hash(wx), "windows": {}}
    groups = []
    for w in windows:
        if cfg.get("deployment"):
            from .deployment import train_cohort
            train = w.steps("train", 15)
            homes, excluded = train_cohort(wide, train)
            hist = meters[meters.time.between(index[train.start], index[train.stop-1])]
            pv = hist.groupby("id", observed=True)["pv_home"].any()
        else:
            homes, excluded = wpuq_source.select_homes(wide, w.years())
        frames = wpuq_source.by_target(wpuq_source.target_frame(wide, homes))
        meta = {"transformer": {"pv_home": 0, "series_code": 0}}
        meta.update({h: {"pv_home": int(bool(pv.get(h, False))), "series_code": int(h[3:])} for h in homes})
        card["windows"][w.name] = {"homes": homes, "excluded": excluded,
                                   "pv_homes": [h for h in homes if meta[h]["pv_home"]]}
        data = {"wpuq": {"series": {15: {t: frames[t] for t in cfg["targets"]}}, "meta": meta, "weather": wx,
                         "index": index}}
        groups.append((data, [w]))
    return groups, {"wpuq": card}


def _hash(frame) -> str:
    h = hashlib.sha256(",".join(map(str, frame.columns)).encode())
    h.update(np.ascontiguousarray(frame.to_numpy(dtype=float)).tobytes())
    return h.hexdigest()


def _meta(ds) -> dict:
    """Pooled-model features per series: feeder id, loads on it, their rated kW, and a scenario code.

    The code is 100 x SimBench scenario (0 today, 1 = 2024, 2 = 2034) + EV share in %.
    """
    rec = ds.card["recipe"]
    scenario = 2 if rec["network"].endswith("_2034") else 1 if rec["network"].endswith("_2024") else 0
    code = 100 * scenario + round(100 * rec["ev_share"])
    loads = ds.elements["loads"]
    meta = {"trafo": {"feeder_id": -1, "n_loads": len(loads), "rated_kw": float(loads.p_rated_kw.sum()),
                      "scenario_code": code}}
    for f in ds.elements["buses"].feeder.unique():
        on = loads.feeder == f
        meta[str(int(f))] = {"feeder_id": int(f), "n_loads": int(on.sum()),
                             "rated_kw": float(loads.p_rated_kw[on].sum()), "scenario_code": code}
    return meta


@dataclass
class _Prep:
    target: str
    interval: int
    horizon: int
    h: int
    direction: str
    source: str
    names: list            # (dataset id, column) per series row
    truth: np.ndarray      # K x N: truth[k, t] = y[k, t + h]
    base: dict             # array name -> K x N forecasts by forecast time
    blocks: dict           # dataset id -> (X float32, y_target, series row, t) of the pooled design
    pw_blocks: dict        # the same with weather at the target time (WPuQ perfect_weather sensitivity)
    Y: np.ndarray          # K x N raw series by step (WPuQ peak limit)
    index: object = None   # WPuQ: UTC time of each step
    winter: np.ndarray | None = None   # WPuQ: target time t + h lies in WINTER_MONTHS (local)


def _prepare(data: dict, cfg: dict, target: str, interval: int, horizon: int) -> _Prep:
    """Window-independent arrays: truth, baselines, PWCF on full-year series, and the pooled design per dataset."""
    spd, h, models = 1440 // interval, horizon // interval, cfg["models"]
    source = cfg.get("source", "simbench")
    direction = (wpuq_source.TARGETS if source == "wpuq" else TARGETS)[target]
    min_days = wpuq_source.PWCF_MIN_DAYS if source == "wpuq" else None   # WPuQ gap rule; SimBench is gap-free
    names, ys = [], []
    for ds_id in data:
        frame = data[ds_id]["series"][interval][target]
        for col in frame.columns:
            names.append((ds_id, str(col)))
            ys.append(frame[col].to_numpy(dtype=float))
    Y = np.vstack(ys)
    truth = np.full_like(Y, np.nan)
    truth[:, :Y.shape[1] - h] = Y[:, h:]
    base = {"reference": np.vstack([pwcf(y, h, spd, direction, PWCF_DAYS, min_days) for y in Y])}
    if {"slot_extreme_28d", "slot_extreme_28d_conformal"} & set(models):
        base["slot_extreme"] = np.vstack([slot_extreme_28d(y, h, spd, direction, PWCF_DAYS, min_days=min_days)
                                          for y in Y])
    if {"slot_extreme_28d_daytype", "slot_extreme_28d_daytype_conformal"} & set(models):
        types = day_types(Y.shape[1], spd)
        base["slot_extreme_daytype"] = np.vstack([slot_extreme_28d(y, h, spd, direction, PWCF_DAYS, types)
                                                  for y in Y])
    if "persistence" in models:
        base["persistence"] = np.vstack([persistence(y, h) for y in Y])
    if "seasonal_week" in models:
        base["seasonal_week"] = np.vstack([seasonal_week(y, h, spd) for y in Y])
    blocks, pw_blocks = {}, {}
    for out, wanted, perfect in ((blocks, set(GBM_PAST) & set(models) or cfg.get("generalisation"), False),
                                 (pw_blocks, set(GBM_PERFECT) & set(models), True)):
        if not wanted:
            continue
        for ds_id in data:
            rows = [k for k, (d, _) in enumerate(names) if d == ds_id]
            series = {names[k][1]: Y[k] for k in rows}   # full-year series: the weekday anchor needs step 0
            if source == "wpuq":
                d = data[ds_id]
                X, yt, key, t, _ = wpuq_source.design(series, d["meta"], d["weather"], d["index"], h, spd, perfect)
            else:
                X, yt, key, t = pooled_design(series, data[ds_id]["meta"], h, spd)
            out[ds_id] = (X.astype(np.float32), yt, np.asarray(rows)[key], t)
    index = winter = None
    if source == "wpuq":
        index = data[next(iter(data))]["index"]
        month = np.asarray(index.tz_convert(wpuq_source.LOCAL_TZ).month)
        winter = np.zeros(len(index), dtype=bool)
        winter[:len(index) - h] = np.isin(month[h:], WINTER_MONTHS)
    return _Prep(target, interval, horizon, h, direction, source, names, truth, base, blocks, pw_blocks, Y, index,
                 winter)


def _prepare_paired(cache: dict, gi: int, data: dict, cfg: dict, target: str, interval: int, horizon: int):
    """(prep, pair): `pair` is None, or for a WPuQ home target whose partner in HOME_PAIR is also configured, the
    partner's available steps aligned to this prep's series, so the per-home scores of both targets use the same
    forecast times. The partner's prep waits in `cache` (key: group, target) until the target loop reaches it."""
    if (gi, target) in cache:
        return cache.pop((gi, target))
    prep = _prepare(data, cfg, target, interval, horizon)
    if cfg.get("source") != "wpuq" or target not in HOME_PAIR or not set(HOME_PAIR) <= set(cfg["targets"]):
        return prep, None
    other_target = next(t for t in HOME_PAIR if t != target)
    other = _prepare(data, cfg, other_target, interval, horizon)
    mine, theirs = _available(prep, cfg["models"]), _available(other, cfg["models"])
    cache[(gi, other_target)] = (other, _align(mine, prep.names, other.names))
    return prep, _align(theirs, other.names, prep.names)


def _available(p: _Prep, models) -> np.ndarray:
    """K x N: steps with a finite truth, every window-independent base forecast, and (with a past-only GBM model) a
    design row, where a GBM forecasts. The perfect-weather sensitivity is left out."""
    ok = np.isfinite(p.truth) & np.logical_and.reduce([np.isfinite(a) for a in p.base.values()])
    if set(GBM_PAST) & set(models):
        has_row = np.zeros_like(ok)
        for _, _, rows, t in p.blocks.values():
            has_row[rows, t] = True
        ok &= has_row
    return ok


def _align(mask: np.ndarray, names: list, to_names: list) -> np.ndarray:
    """Rows of `mask` (series `names`) reordered to `to_names` (by series column); False for a series not in it."""
    row = {series: k for k, (_, series) in enumerate(names)}
    empty = np.zeros(mask.shape[1], dtype=bool)
    return np.vstack([mask[row[s]] if s in row else empty for _, s in to_names])


def peak_limit(y: np.ndarray, w, interval: int) -> float:
    """The WPuQ peak-event limit: PEAK_PERCENTILE of the series over the split's validation steps (NaN left out).

    Validation, not train (spec, Scores): the 2019 cold spell in train set a limit no test step reached."""
    return float(np.nanpercentile(np.asarray(y, dtype=float)[w.steps("val", interval)], PEAK_PERCENTILE))


def _window(p: _Prep, cfg: dict, w: Window, pair: np.ndarray | None = None) -> tuple[list, dict, list]:
    n = p.truth.shape[1]
    val0 = w.steps("val", p.interval).start
    test = w.steps("test", p.interval)
    if test.stop > n:
        raise ConfigError(f"window {w.name!r}: test days end after the data ({n} steps)")
    t = np.arange(n)
    cal = (t >= val0) & (t + p.h < test.start)
    scored = (t >= test.start) & (t + p.h < test.stop)
    key = {"target": p.target, "horizon_min": p.horizon, "interval_min": p.interval, "window": w.name}
    levels, models = list(cfg["levels"]), cfg["models"]
    seed, cap = cfg.get("seed", 0), cfg.get("max_train_rows", MAX_TRAIN_ROWS)

    base = dict(p.base)
    fit = dict(key, train_rows_available=0, train_rows_used=0)
    for suffix, blocks, point, quantile in (("", p.blocks, {"gbm_point", "gbm_conformal"}, "gbm_quantile"),
                                            ("_perfect_weather", p.pw_blocks, {"gbm_conformal_perfect_weather"},
                                             "gbm_quantile_perfect_weather")):
        if not (point | {quantile}) & set(models):
            continue
        ids = list(blocks)
        X, y, avail = _train_rows(p, ids, w, seed, cap, blocks)
        fit.update({f"train_rows_available{suffix}": avail, f"train_rows_used{suffix}": len(y)})
        if point & set(models):
            base[f"gbm{suffix}"] = _predict(p, fit_gbm(X, y, seed=seed), ids, val0, test.stop, blocks)
        if quantile in models:
            for lv in levels:
                q = lv if p.direction == "upper" else 1.0 - lv
                base[f"q{lv}{suffix}"] = _predict(p, fit_gbm(X, y, "quantile", q, seed), ids, val0, test.stop,
                                                  blocks)

    # common validation and test steps of every headline model; the perfect-weather sensitivity is scored on its own
    # steps within these (`own`), so adding it never changes a headline row
    finite = _available(p, models) & np.logical_and.reduce(
        [np.isfinite(a) for name, a in base.items() if not name.endswith(PERFECT)])
    vm, tm = cal & finite, scored & finite
    pw = [np.isfinite(a) for name, a in base.items() if name.endswith(PERFECT)]
    pw_ok = np.logical_and.reduce(pw) if pw else finite

    def own(model):
        return (vm & pw_ok, tm & pw_ok) if model in GBM_PERFECT else (vm, tm)
    if not vm.any() or not tm.any():
        raise ConfigError(f"window {w.name!r}: no validation or test step where every model has a forecast")
    d = p.direction
    peaks = p.source == "wpuq" and p.target == PEAK_TARGET
    if peaks:
        limit = peak_limit(p.Y[0], w, p.interval)
        fit.update(peak_limit_kw=limit, limit_from=PEAK_LIMIT_FROM)
    p_star = scoring.success_rate(p.truth[vm], base["reference"][vm], d)   # reference validation success: matched
    fit.update(validation_steps=int(vm.sum()), reference_validation_success=p_star)
    if p.source == "wpuq":   # steps left out for NaN (truth, a feature, or a model without a forecast)
        k = p.truth.shape[0]
        fit["steps_left_out"] = {"val": int(k * cal.sum() - vm.sum()), "test": int(k * scored.sum() - tm.sum())}
        if p.blocks:
            train = (t >= w.steps("train", p.interval).start) & (t + p.h < val0)
            ts = np.concatenate([b[3] for b in p.blocks.values()])
            fit["gbm_rows_dropped_nan"] = {part: int(k * m.sum() - m[ts].sum())
                                           for part, m in (("train", train), ("val", cal), ("test", scored))}

    if p.source == "wpuq" and p.target in ("home_total", "home_household"):   # per home, NaN left out
        tr_steps = p.Y[:, w.steps("train", p.interval)]
        train_mean = np.array([np.nanmean(r) if np.isfinite(r).any() else np.nan for r in tr_steps])

    def events(forecast, tm=tm):
        if p.source != "wpuq":
            return _events(p, forecast, tm, test)
        if peaks and cfg.get("deployment"):
            from .deployment import alarms
            ev = _events(p, forecast, tm, test, limit)
            y = np.where(tm, p.truth, np.nan)[0, test]
            f = np.where(tm, forecast, np.nan)[0, test]
            history = p.Y[0, w.steps("val", p.interval)]
            ev["deployment"] = {str(q): alarms(y, f, np.nanquantile(history, q), p.h)
                                for q in (.95, .98, .99)}
            return ev
        return _events(p, forecast, tm, test, limit) if peaks else NA_EVENTS_HOME

    def score(model, level, bound, offset=None, crps="n/a"):
        tm = own(model)[1]
        tb, bb = p.truth[tm], bound[tm]
        lv = p_star if level == "matched" else level
        if offset is not None and not math.isfinite(offset):   # too few validation residuals: no bound exists
            return dict(key, model=model, level=level, success=NA_INFINITE, margin=NA_INFINITE,
                        pinball=NA_INFINITE, crps=crps, events=NA_INFINITE, n_steps=int(tm.sum()),
                        n_series=int(tm.any(1).sum()), offset=NA_INFINITE, matched_success=None, feeder_wins=None)
        row = dict(key, model=model, level=level, success=scoring.success_rate(tb, bb, d),
                   margin=scoring.mean_margin(tb, bb, d), pinball=scoring.pinball(tb, bb, lv, d), crps=crps,
                   events=events(bound, tm), n_steps=int(tm.sum()), n_series=int(tm.any(1).sum()),
                   offset=offset, matched_success=p_star if level == "matched" else None,
                   feeder_wins=(_feeder_wins(p, bound, base["reference"], tm)
                                if level == "matched" and model != scoring.PWCF else None))
        if p.source == "wpuq" and p.target in ("home_total", "home_household") and "persistence" in base:
            row["per_series"] = _per_series(p, bound, base["persistence"], tm if pair is None else tm & pair, lv,
                                            train_mean)
        return row

    rows = []
    for model in models:
        if model in POINT:
            err = p.truth[tm] - base[POINT[model]][tm]
            rows.append(dict(key, model=model, level="point", n_steps=int(tm.sum()),
                             n_series=int(tm.any(1).sum()), mae=float(np.mean(np.abs(err))),
                             rmse=float(np.sqrt(np.mean(err ** 2))),
                             **({"events": events(base[POINT[model]])} if p.source == "wpuq" else {})))
        elif model in RAW_MODELS:
            rows.append(score(model, "matched", base[RAW_MODELS[model]]))
        elif model in OFFSET_MODELS:
            b, (vo, to) = base[OFFSET_MODELS[model]], own(model)
            r = _residuals(p.truth[vo], b[vo], d)
            crps = _crps(p.truth[to], b[to], r, d)
            for lv in levels:
                off = conformal_offset(r, lv)
                rows.append(score(model, lv, apply_offset(b, off, d), off, crps))
            off = offset_for_success(r, p_star)
            rows.append(score(model, "matched", apply_offset(b, off, d), off, crps))
        elif model in QUANTILE_MODELS:
            sfx = QUANTILE_MODELS[model]
            for lv in levels:
                rows.append(score(model, lv, base[f"q{lv}{sfx}"]))
            b = base[f"q{max(levels)}{sfx}"]   # matched: the highest-level quantile model, shifted on validation
            vo = own(model)[0]
            off = offset_for_success(_residuals(p.truth[vo], b[vo], d), p_star)
            rows.append(score(model, "matched", apply_offset(b, off, d), off))
    gen = [g for pair in cfg.get("generalisation", []) for g in _generalise(p, cfg, w, pair, cal, scored)]
    week_window = "main" if "main" in cfg["windows"] else cfg["windows"][0]   # the peak-week figure's case
    if (peaks and p.horizon == min(cfg["horizons_min"]) and w.name == week_window
            and {"gbm_point", "gbm_conformal"} <= set(models)):
        off = offset_for_success(_residuals(p.truth[vm], base["gbm"][vm], d), p_star)
        shown = {"gbm_point": base["gbm"], "pwcf": base["reference"],
                 "gbm_conformal (matched)": apply_offset(base["gbm"], off, d)}
        fit["peak_week"] = {"window": w.name, **_peak_week(p, tm, test, limit, shown)}
    return rows, fit, gen


def _per_series(p: _Prep, bound: np.ndarray, persist: np.ndarray, tm: np.ndarray, level: float,
                train_mean: np.ndarray) -> list[dict]:
    """Per series (home) and part (all test steps, winter target times, the rest): pinball of the bound and of
    persistence at the same level and steps, skill = 1 - their ratio, mean margin (kW) and relative margin = margin /
    the home's train-period mean of the same target (`train_mean`, one per series; None unless that mean is > 0).
    None where a part has no step."""
    out = []
    for k, (_, series) in enumerate(p.names):
        mean = float(train_mean[k]) if np.isfinite(train_mean[k]) else None
        for part, m in (("all", tm[k]), ("winter", tm[k] & p.winter), ("rest", tm[k] & ~p.winter)):
            e = {"series": series, "part": part, "n_steps": int(m.sum()), "pinball": None,
                 "persistence_pinball": None, "skill": None, "margin": None, "train_mean": mean,
                 "relative_margin": None}
            if m.any():
                tr = p.truth[k, m]
                pb = scoring.pinball(tr, bound[k, m], level, p.direction)
                pp = scoring.pinball(tr, persist[k, m], level, p.direction)
                margin = scoring.mean_margin(tr, bound[k, m], p.direction)
                e.update(pinball=pb, persistence_pinball=pp, skill=1.0 - pb / pp if pp > 0 else None,
                         margin=margin, relative_margin=margin / mean if mean is not None and mean > 0 else None)
            out.append(e)
    return out


def _peak_week(p: _Prep, tm: np.ndarray, test: slice, limit: float, forecasts: dict) -> dict:
    """Seven days of the test part around the highest scored transformer value, by target time; NaN (None) where a
    step is not scored."""
    spd = 1440 // p.interval
    t = np.flatnonzero(tm[0])
    peak = int(t[np.argmax(p.truth[0, t])])
    start = min(max((peak // spd - 3) * spd, test.start), max(test.stop - 7 * spd, test.start))
    sl = slice(start, min(start + 7 * spd, test.stop))

    def values(a):
        return [float(v) if ok else None for v, ok in zip(a[0, sl], tm[0, sl])]

    return {"horizon_min": p.horizon, "step_min": p.interval, "limit_kw": limit,
            "first_target_time": str(p.index[sl.start + p.h]), "truth": values(p.truth),
            **{name: values(a) for name, a in forecasts.items()}}


def _train_rows(p: _Prep, ids: list, w: Window, seed: int, cap: int, blocks: dict | None = None):
    """Training rows (target time before validation) of the given datasets, subsampled to `cap` with `seed`."""
    train0, val0 = w.steps("train", p.interval).start, w.steps("val", p.interval).start
    blocks = p.blocks if blocks is None else blocks
    Xs, ys = [], []
    for ds_id in ids:
        X, y, _, t = blocks[ds_id]
        sel = (t >= train0) & (t + p.h < val0)
        Xs.append(X[sel])
        ys.append(y[sel])
    X, y = np.vstack(Xs), np.concatenate(ys)
    avail = len(y)
    if avail > cap:
        keep = np.sort(np.random.default_rng(seed).choice(avail, cap, replace=False))
        X, y = X[keep], y[keep]
    return X, y, avail


def _predict(p: _Prep, model, ids: list, start: int, stop: int, blocks: dict | None = None) -> np.ndarray:
    """K x N array of the model's forecasts for forecast times in [start, stop) of the given datasets; NaN elsewhere."""
    out = np.full(p.truth.shape, np.nan)
    for ds_id in ids:
        X, _, rows, t = (p.blocks if blocks is None else blocks)[ds_id]
        sel = (t >= start) & (t < stop)
        if sel.any():
            out[rows[sel], t[sel]] = model.predict(X[sel])
    return out


def _residuals(truth: np.ndarray, base: np.ndarray, direction: str) -> np.ndarray:
    return truth - base if direction == "upper" else base - truth


def _crps(truth: np.ndarray, base: np.ndarray, r: np.ndarray, direction: str) -> float:
    """CRPS of the conformal predictive distribution: base + validation residual quantiles at 0.05 ... 0.95."""
    if direction == "upper":
        qs = {lv: base + np.quantile(r, lv) for lv in CRPS_LEVELS}
    else:
        qs = {lv: base - np.quantile(r, 1.0 - lv) for lv in CRPS_LEVELS}
    return scoring.crps_from_quantiles(truth, qs)


def _events(p: _Prep, bound: np.ndarray, tm: np.ndarray, test: slice, limit: float | None = None) -> dict:
    """Event scores over every series' test window, NaN outside the common steps and between series (no run joins).
    With `limit` (WPuQ transformer): `scoring.peak_events` at that limit; otherwise `LIMITS[target]`."""
    tr = np.where(tm, p.truth, np.nan)[:, test]
    bd = np.where(tm, bound, np.nan)[:, test]
    sep = np.full((len(tr), 1), np.nan)
    if limit is not None:
        return {**scoring.peak_events(np.hstack([tr, sep]).ravel(), np.hstack([bd, sep]).ravel(), limit, p.h,
                                      p.interval), "limit_from": PEAK_LIMIT_FROM}
    return scoring.events(np.hstack([tr, sep]).ravel(), np.hstack([bd, sep]).ravel(), LIMITS[p.target],
                          p.direction, p.h, p.interval)


def _feeder_wins(p: _Prep, bound: np.ndarray, pwcf: np.ndarray, tm: np.ndarray) -> int:
    """Series where this bound's success >= the reference's and its margin < the reference's (same steps)."""
    wins = 0
    for k in np.flatnonzero(tm.any(1)):
        m, d = tm[k], p.direction
        tr = p.truth[k, m]
        if (scoring.success_rate(tr, bound[k, m], d) >= scoring.success_rate(tr, pwcf[k, m], d)
                and scoring.mean_margin(tr, bound[k, m], d) < scoring.mean_margin(tr, pwcf[k, m], d)):
            wins += 1
    return wins


def _generalise(p: _Prep, cfg: dict, w: Window, pair: list, cal: np.ndarray, scored: np.ndarray) -> list[dict]:
    """gbm_conformal fitted and calibrated on `train` only, scored on `test` without refitting.

    Series are matched by column (feeder index from the busbar; "trafo"); unmatched feeders are dropped and counted.
    """
    a, b = pair
    cols_a = {c for d, c in p.names if d == a}
    cols_b = {c for d, c in p.names if d == b}
    ka = np.array([k for k, (d, _) in enumerate(p.names) if d == a], dtype=int)
    kb = np.array([k for k, (d, c) in enumerate(p.names) if d == b and c in cols_a], dtype=int)
    seed = cfg.get("seed", 0)
    X, y, _ = _train_rows(p, [a], w, seed, cfg.get("max_train_rows", MAX_TRAIN_ROWS))
    model = fit_gbm(X, y, seed=seed)
    val0, test = w.steps("val", p.interval).start, w.steps("test", p.interval)
    on_a = _predict(p, model, [a], val0, test.start)
    # the same model on dataset b's own features (no refit): predict b's rows with a's model
    on_b = _predict(p, model, [b], test.start, test.stop)
    d, pw = p.direction, p.base["reference"]
    va = np.zeros(p.truth.shape, dtype=bool)
    va[ka] = cal & np.isfinite(p.truth[ka]) & np.isfinite(on_a[ka]) & np.isfinite(pw[ka])
    tb = np.zeros_like(va)
    tb[kb] = scored & np.isfinite(p.truth[kb]) & np.isfinite(on_b[kb]) & np.isfinite(pw[kb])
    base_key = {"train": a, "test": b, "target": p.target, "horizon_min": p.horizon, "interval_min": p.interval,
                "window": w.name}
    if not len(kb):
        return [dict(base_key, skipped="no matched feeders")]
    if not va.any() or not tb.any():
        return [dict(base_key, skipped="no common steps")]
    p_star = scoring.success_rate(p.truth[va], pw[va], d)
    r = _residuals(p.truth[va], on_a[va], d)
    offsets = [(lv, conformal_offset(r, lv)) for lv in cfg["levels"]] + [("matched", offset_for_success(r, p_star))]
    truth = p.truth[tb]
    out = []
    for level, off in offsets:
        bound = apply_offset(on_b, off, d)[tb]
        shared = {"feeders_scored": sorted((p.names[k][1] for k in kb), key=_col_order),
                  "dropped_feeders": len(cols_a ^ cols_b)}
        if not math.isfinite(off):
            out.append(dict(base_key, model="gbm_conformal", level=level, offset=NA_INFINITE, success=NA_INFINITE,
                            margin=NA_INFINITE, n_steps=int(tb.sum()), reference_success=NA_INFINITE,
                            reference_margin=NA_INFINITE, **shared))
            continue
        out.append({**base_key, "model": "gbm_conformal", "level": level,
                    "offset": off, "success": scoring.success_rate(truth, bound, d),
                    "margin": scoring.mean_margin(truth, bound, d), "n_steps": int(tb.sum()),
                    "reference_success": scoring.success_rate(truth, pw[tb], d),
                    "reference_margin": scoring.mean_margin(truth, pw[tb], d),
                    **shared})
    return out


def _col_order(col: str):
    return (0, int(col)) if col.isdigit() else (1, col)


def _json(o):
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    raise TypeError(f"not JSON serialisable: {type(o).__name__}")
