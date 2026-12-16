"""Point baselines, one gradient-boosting model pooled over all feeders, and conformal offsets.

Every forecast array is indexed by the forecast time t: element t forecasts t + horizon_steps and is built only
from values at or before t. Step 0 is 00:00 on Fri 1 Jan 2016 (as in `pwcf.day_types`). The feature recipe
follows v0.1 `forecast.features`, with the lags given in steps of the series' own interval.

A conformal offset turns a point forecast into a bound: `apply_offset(point, offset, "upper")` = point + offset.
Residuals are the worst-side excess of the truth over the point forecast: `truth - point` for an upper bound,
`point - truth` for a lower bound, so a step is covered exactly when its residual is <= the offset.
"""
from __future__ import annotations

import math

import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor

META_KEYS = ("feeder_id", "n_loads", "rated_kw", "scenario_code")
FRIDAY = 4  # weekday of step 0, Monday = 0


def persistence(y: np.ndarray, horizon_steps: int) -> np.ndarray:
    """Element t is y[t]; NaN where t + horizon_steps lies beyond the series."""
    out = np.asarray(y, dtype=float).copy()
    out[len(out) - horizon_steps:] = np.nan
    return out


def seasonal_week(y: np.ndarray, horizon_steps: int, steps_per_day: int) -> np.ndarray:
    """Element t is y[t + horizon_steps - week]; NaN where that is before the start or the target is beyond the end."""
    week = 7 * steps_per_day
    if not 1 <= horizon_steps <= week:
        raise ValueError(f"horizon_steps must be in 1..{week} for a causal weekly baseline, got {horizon_steps}")
    return _shift(np.asarray(y, dtype=float), week - horizon_steps)[:len(y)] * _valid_target(len(y), horizon_steps)


def pooled_design(series: dict[str, np.ndarray], meta: dict[str, dict], horizon_steps: int,
                  steps_per_day: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Stack the features of every series into one design matrix for a pooled model.

    Returns X, y_target, series_key_idx (index into list(series)) and t_idx (forecast time). Rows whose features
    or target are undefined (the first week, the last horizon_steps steps) are dropped.
    """
    if steps_per_day % 24:
        raise ValueError(f"steps_per_day must be a multiple of 24, got {steps_per_day}")
    blocks, targets, keys, times = [], [], [], []
    for k, (name, y) in enumerate(series.items()):
        y = np.asarray(y, dtype=float)
        x = _features(y, steps_per_day)
        m = np.tile([float(meta[name][key]) for key in META_KEYS], (len(y), 1))
        x = np.column_stack([x, m])
        yt = _shift(y, -horizon_steps)
        ok = ~np.isnan(x).any(axis=1) & ~np.isnan(yt)
        blocks.append(x[ok])
        targets.append(yt[ok])
        times.append(np.flatnonzero(ok))
        keys.append(np.full(ok.sum(), k))
    return np.vstack(blocks), np.concatenate(targets), np.concatenate(keys), np.concatenate(times)


def fit_gbm(X: np.ndarray, y: np.ndarray, loss: str = "squared_error", quantile: float | None = None,
            seed: int = 0) -> HistGradientBoostingRegressor:
    return HistGradientBoostingRegressor(loss=loss, quantile=quantile, max_iter=300, learning_rate=0.05, early_stopping=False,
                                         random_state=seed).fit(X, y)


def conformal_offset(residuals: np.ndarray, level: float) -> float:
    """Split-conformal offset: the ceil((n + 1) * level)-th smallest residual; inf if n is too small for level."""
    r = _sorted_finite(residuals)
    k = math.ceil((len(r) + 1) * level - 1e-9)  # tolerance: (n + 1) * level is often an integer up to rounding
    return math.inf if k > len(r) else float(r[max(k, 1) - 1])


def offset_for_success(residuals: np.ndarray, success: float) -> float:
    """Smallest offset whose share of residuals <= offset is >= success (level matching on validation)."""
    if not 0.0 < success <= 1.0:
        raise ValueError(f"success must be in (0, 1], got {success}")
    r = _sorted_finite(residuals)
    shares = np.arange(1, len(r) + 1) / len(r)
    return float(r[np.searchsorted(shares, success, side="left")])


def apply_offset(point: np.ndarray, offset: float, direction: str) -> np.ndarray:
    if direction == "upper":
        return np.asarray(point, dtype=float) + offset
    if direction == "lower":
        return np.asarray(point, dtype=float) - offset
    raise ValueError(f"direction must be 'upper' or 'lower', got {direction!r}")


def _features(y: np.ndarray, spd: int) -> np.ndarray:
    t = np.arange(len(y))
    tod = (t % spd) / spd
    dow = (t // spd + FRIDAY) % 7
    week = 7 * spd
    cols = [np.sin(2 * np.pi * tod), np.cos(2 * np.pi * tod), dow, (dow >= 5).astype(float)]
    for lag in (0, 1, 2, 3, 4, 8, spd - 4, spd, week - 4, week):
        cols.append(_shift(y, lag))
    cols.append(_rolling_mean(y, spd // 24))
    cols.append(_rolling_mean(y, spd))
    return np.column_stack(cols)


def _shift(x: np.ndarray, lag: int) -> np.ndarray:
    """out[t] = x[t - lag], NaN where t - lag is outside the series (a negative lag looks ahead)."""
    n = len(x)
    out = np.full(n, np.nan)
    out[max(lag, 0):n + min(lag, 0)] = x[max(-lag, 0):n - max(lag, 0)]
    return out


def _rolling_mean(x: np.ndarray, n: int) -> np.ndarray:
    """Mean of x[t - n + 1 .. t]."""
    c = np.concatenate([[0.0], np.cumsum(x)])
    out = np.full(len(x), np.nan)
    out[n - 1:] = (c[n:] - c[:-n]) / n
    return out


def _valid_target(n: int, horizon_steps: int) -> np.ndarray:
    return np.where(np.arange(n) + horizon_steps < n, 1.0, np.nan)


def _sorted_finite(residuals: np.ndarray) -> np.ndarray:
    r = np.asarray(residuals, dtype=float)
    if r.size == 0 or not np.isfinite(r).all():
        raise ValueError("residuals must be a non-empty array of finite values")
    return np.sort(r)
