"""Worst-case bounds by time-of-day slot: the published PWCF rule (the verdict reference) and the slot-extreme baseline.

`pwcf` is the Simple Pseudo-Worst-Case Forecasting method of R. Balouchi Anaraki, "Enhancing Situational Awareness
in Low-Voltage Grids through Digital Process Twins and Data-Driven Methods", Dr.-Ing. thesis, TU Dortmund, 2025,
§4.2.1, Eqs. (4.1)-(4.17) (spec section 7.1): a 5-point smoothed per-slot mean profile of the last 28 days, shifted
by one daily constant towards the per-slot extremes and pulled towards the latest measurements. She defines it for
the next sample only; at longer horizons I apply the same formula at the target slot (spec 7.1, call (a)).

`slot_extreme_28d` is the study baseline, not the published method: the per-slot maximum (minimum) of the past 28 days.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

from gridsense.datasets import HOLIDAYS_2016


def day_types(n_steps: int, steps_per_day: int) -> np.ndarray:
    """0 weekday, 1 weekend or German 2016 holiday, per step; step 0 is 00:00 on Fri 1 Jan 2016."""
    days = pd.Timestamp("2016-01-01") + pd.to_timedelta(np.arange(-(-n_steps // steps_per_day)), unit="D")
    per_day = ((days.dayofweek >= 5) | days.isin(HOLIDAYS_2016)).astype(int)
    return np.repeat(per_day, steps_per_day)[:n_steps]


def _check(direction: str, horizon_steps: int) -> None:
    if direction not in ("upper", "lower"):
        raise ValueError(f"direction must be 'upper' or 'lower', got {direction!r}")
    if horizon_steps < 1:
        raise ValueError(f"horizon_steps must be >= 1, got {horizon_steps}")


def _window_stats(win: np.ndarray, direction: str, min_days: int | None) -> tuple[np.ndarray, np.ndarray]:
    """Per-slot mean and extreme over the window's last axis. Without `min_days` a NaN in the window gives NaN (her
    rule on gap-free data); with it NaN days are skipped and a slot with fewer than `min_days` valid days is NaN."""
    mean = win.mean(axis=-1)
    ext = win.max(axis=-1) if direction == "upper" else win.min(axis=-1)
    if min_days is None:
        return mean, ext
    valid = ~np.isnan(win)
    count = valid.sum(axis=-1)
    redo = np.isnan(mean) & (count >= min_days)   # only windows with a gap change: gap-free values stay exact
    with np.errstate(invalid="ignore", divide="ignore"):
        mean[redo] = (np.where(valid, win, 0.0).sum(axis=-1) / count)[redo]
    fill = -np.inf if direction == "upper" else np.inf
    gap_ext = np.where(valid, win, fill).max(axis=-1) if direction == "upper" else np.where(valid, win, fill).min(axis=-1)
    ext[redo] = gap_ext[redo]
    return mean, ext


def pwcf(y: np.ndarray, horizon_steps: int, steps_per_day: int, direction: str, days: int = 28,
         min_days: int | None = None) -> np.ndarray:
    """Her PWCF bound (Eqs. 4.1-4.17). Element t is the bound for time s = t + horizon_steps, from y[: t + 1] only.

    Window: the last days * steps_per_day samples ending at t, grouped by time-of-day slot (each slot has `days`
    values). v_base, v_max, v_min = per-slot mean, max, min; v_bar = centred 5-point moving average of v_base,
    wrapping around midnight. Border = v_bar[slot(s)] + mean(v_max) - mean(v_base) (upper) or + mean(v_min) -
    mean(v_base) (lower). lt_adj / st_adj = mean of the last 6 / 2 values up to t minus the mean of v_bar at their
    slots. Upper = max(border, border + (lt_adj + st_adj) / 2, border + lt_adj, y[t], y[t - 1]); lower the min.
    NaN before the first full window (or before six values exist), where s lies beyond the series, and where
    the window holds a NaN. With `min_days` (WPuQ gap rule, spec 2026-12-14-district): a NaN day is skipped per slot
    and a slot with fewer than `min_days` valid days of `days` gives NaN; NaN among the last six values stays NaN.
    """
    _check(direction, horizon_steps)
    y = np.asarray(y, dtype=float)
    n, spd, h = len(y), steps_per_day, horizon_steps
    out = np.full(n, np.nan)
    t_all = np.arange(max(days * spd, 6) - 1, n - h)
    if t_all.size == 0:
        return out
    n_days = -(-n // spd)
    grid = np.full(n_days * spd, np.nan)
    grid[:n] = y
    win = sliding_window_view(grid.reshape(n_days, spd), days, axis=0)   # row r: days r .. r + days - 1
    mean_by_day, ext_by_day = _window_stats(win, direction, min_days)
    slots = np.arange(spd)
    for t in np.array_split(t_all, -(-t_all.size // 4096)):   # blocks keep the (steps x slots) arrays small
        day, slot = np.divmod(t, spd)
        # slot j's newest occurrence at or before t is on day `day` if j <= slot, else on the day before
        row = np.where(slots <= slot[:, None], day[:, None], day[:, None] - 1) - (days - 1)
        v_base = mean_by_day[row, slots]
        v_bar = sum(np.roll(v_base, k, axis=1) for k in range(-2, 3)) / 5
        shift = ext_by_day[row, slots].mean(axis=1) - v_base.mean(axis=1)
        k = np.arange(len(t))
        border = v_bar[k, (t + h) % spd] + shift

        def adjustment(m: int) -> np.ndarray:
            recent = t[:, None] - np.arange(m)
            return y[recent].mean(axis=1) - v_bar[k[:, None], recent % spd].mean(axis=1)

        lt_adj, st_adj = adjustment(6), adjustment(2)
        terms = np.vstack([border, border + (lt_adj + st_adj) / 2, border + lt_adj, y[t], y[t - 1]])
        out[t] = terms.max(axis=0) if direction == "upper" else terms.min(axis=0)
    return out


def slot_extreme_28d(y: np.ndarray, horizon_steps: int, steps_per_day: int, direction: str,
                        days: int = 28, day_type: np.ndarray | None = None,
                        min_days: int | None = None) -> np.ndarray:
    """Element t is the bound for time t + horizon_steps, computed only from y[: t + 1].

    It aggregates y at the target's time-of-day slot over the `days` most recent occurrences at or before t
    (with `day_type`, only occurrences on days of the same type as the target day). NaN where fewer than
    `days` such occurrences exist, and where the target time t + horizon_steps lies beyond the series. With
    `min_days`, NaN occurrences are skipped and fewer than `min_days` valid ones give NaN (as in `pwcf`).
    """
    _check(direction, horizon_steps)
    y = np.asarray(y, dtype=float)
    n, spd = len(y), steps_per_day
    n_days = -(-n // spd)
    grid = np.full(n_days * spd, np.nan)
    grid[:n] = y
    grid = grid.reshape(n_days, spd)
    types = np.zeros(n_days, dtype=int) if day_type is None else np.asarray(day_type)[::spd][:n_days]
    k0 = -(-horizon_steps // spd)  # occurrences at day offset >= k0 are at or before t
    out = np.full(n, np.nan)
    for c in np.unique(types):
        days_c = np.flatnonzero(types == c)
        if len(days_c) < days:
            continue
        rolled = np.full((len(days_c), spd), np.nan)
        rolled[days - 1:] = _window_stats(sliding_window_view(grid[days_c], days, axis=0), direction, min_days)[1]
        # per target day D of this type: newest usable occurrence is the last same-type day <= D - k0
        q = np.searchsorted(days_c, days_c - k0, side="right") - 1
        for D, qi in zip(days_c, q):
            if qi < 0:
                continue
            s = D * spd + np.arange(spd)  # target times
            t = s - horizon_steps
            keep = (t >= 0) & (s < n)
            out[t[keep]] = rolled[qi][keep]
    return out
