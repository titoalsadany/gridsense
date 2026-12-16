"""WPuQ as a source for the forecasting harness (spec docs/specs/2026-12-14-district-wpuq-forecasting.md, approach A).

Targets on the full 15-min UTC grid (step 0 = 00:00 UTC on 1 Jan of the first WPuQ year), the homes kept by the
meters coverage rule, the split as step slices, and the GBM design. Missing values are never filled.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from gridsense import wpuq
from gridsense.wpuq_audit import TRANSFORMER, covered

TARGETS = {"transformer": "upper", "home_total": "upper", "home_household": "upper", "heat_pump": "upper"}
PWCF_MIN_DAYS = 14
ORIGIN = pd.Timestamp(f"{wpuq.YEARS[0]}-01-01", tz="UTC")
LOCAL_TZ = "Europe/Berlin"
# Public holidays of Lower Saxony 2018-2020: Niedersaechsisches Feiertagsgesetz (NFeiertagsG) section 2; Reformation
# Day (31 Oct) is a permanent holiday there from 2018. Easter-based dates checked against dateutil in the tests.
HOLIDAYS_NI = pd.to_datetime([
    "2018-01-01", "2018-03-30", "2018-04-02", "2018-05-01", "2018-05-10", "2018-05-21", "2018-10-03", "2018-10-31",
    "2018-12-25", "2018-12-26",
    "2019-01-01", "2019-04-19", "2019-04-22", "2019-05-01", "2019-05-30", "2019-06-10", "2019-10-03", "2019-10-31",
    "2019-12-25", "2019-12-26",
    "2020-01-01", "2020-04-10", "2020-04-13", "2020-05-01", "2020-05-21", "2020-06-01", "2020-10-03", "2020-10-31",
    "2020-12-25", "2020-12-26"]).date


@dataclass(frozen=True)
class SplitWindow:
    """A named WPuQ split as step ranges on the grid from ORIGIN; same `steps(part, interval)` contract as Window."""
    name: str
    parts: dict          # part -> (first step time, last step time), both inclusive, UTC

    def steps(self, part: str, interval_min: int) -> slice:
        first, last = self.parts[{"val": "validation"}.get(part, part)]
        step = pd.Timedelta(minutes=interval_min)
        return slice(int((first - ORIGIN) / step), int((last - ORIGIN) / step) + 1)

    def years(self) -> list[int]:
        return list(range(self.parts["train"][0].year, self.parts["test"][1].year + 1))


def split_window(name: str, path=None) -> SplitWindow:
    return SplitWindow(name, wpuq.split(name, path))


def grid(meters: pd.DataFrame) -> pd.DatetimeIndex:
    """15-min UTC grid from ORIGIN to the end of the last day with data."""
    end = meters["time"].max().floor("D") + pd.Timedelta(days=1)
    return pd.date_range(ORIGIN, end, freq="15min", inclusive="left")


def wide_p(meters: pd.DataFrame, index: pd.DatetimeIndex) -> pd.DataFrame:
    """time x meter id table of p_kw on `index` (NaN where a meter has no value)."""
    w = meters.pivot(index="time", columns="id", values="p_kw")
    w.columns = [str(c) for c in w.columns]
    return w.reindex(index)


def select_homes(wide: pd.DataFrame, years: list[int]) -> tuple[list[str], dict]:
    """Homes whose household and heat-pump meters both pass `wpuq_audit.covered` in every year; (homes, the meters
    left out per year). A home absent in a year is left out."""
    homes = sorted({c for c in wide.columns if c.startswith("SFH") and not c.endswith("_HP")}
                   & {c.removesuffix("_HP") for c in wide.columns if c.endswith("_HP")}, key=lambda c: int(c[3:]))
    meters = [TRANSFORMER] + [c for h in homes for c in (h, f"{h}_HP")]
    excluded, keep = {}, set(homes)
    for y in years:
        kept, dropped = covered(wide.loc[wide.index.year == y, meters])
        excluded[str(y)] = dropped
        keep &= {h for h in homes if h in kept.columns and f"{h}_HP" in kept.columns}
    return [h for h in homes if h in keep], excluded


def target_frame(wide: pd.DataFrame, homes: list[str]) -> pd.DataFrame:
    """Columns `transformer`, `home_total:<id>`, `home_household:<id>`, `heat_pump:<id>` (kW); home_total is NaN
    where either part is NaN."""
    cols = {"transformer": wide[TRANSFORMER]}
    for h in homes:
        cols[f"home_total:{h}"] = wide[h] + wide[f"{h}_HP"]
    for h in homes:
        cols[f"home_household:{h}"] = wide[h]
    for h in homes:
        cols[f"heat_pump:{h}"] = wide[f"{h}_HP"]
    return pd.DataFrame(cols, index=wide.index)


def by_target(frame: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """target -> frame with one column per series (home id, or "transformer")."""
    out = {}
    for t in TARGETS:
        cols = [c for c in frame.columns if c == t or c.startswith(f"{t}:")]
        out[t] = frame[cols].rename(columns=lambda c: c.split(":", 1)[-1])
    return out


def _shift(x: np.ndarray, lag: int) -> np.ndarray:
    """out[t] = x[t - lag], NaN outside (a negative lag looks ahead)."""
    n, out = len(x), np.full(len(x), np.nan)
    out[max(lag, 0):n + min(lag, 0)] = x[max(-lag, 0):n - max(lag, 0)]
    return out


def _rolling_mean(x: np.ndarray, n: int) -> np.ndarray:
    """Mean of x[t - n + 1 .. t]; NaN if any of them is NaN (a gap never spreads beyond its window)."""
    bad = np.concatenate([[0], np.cumsum(np.isnan(x))])
    c = np.concatenate([[0.0], np.cumsum(np.nan_to_num(x))])
    out = np.full(len(x), np.nan)
    ok = bad[n:] - bad[:-n] == 0
    out[n - 1:] = np.where(ok, (c[n:] - c[:-n]) / n, np.nan)
    return out


def calendar(index: pd.DatetimeIndex) -> np.ndarray:
    """Per step, in local time: sin and cos of the time of day, weekday (Mon 0), weekend-or-holiday flag."""
    local = index.tz_convert(LOCAL_TZ)
    tod = (local.hour * 60 + local.minute).to_numpy() / 1440
    dow = local.dayofweek.to_numpy()
    off = (dow >= 5) | pd.Index(local.date).isin(HOLIDAYS_NI)
    return np.column_stack([np.sin(2 * np.pi * tod), np.cos(2 * np.pi * tod), dow, off]).astype(float)


def design(series: dict[str, np.ndarray], meta: dict[str, dict], weather: pd.DataFrame, index: pd.DatetimeIndex,
           horizon_steps: int, steps_per_day: int, perfect_weather: bool = False):
    """Pooled GBM design indexed by forecast time t for target y[t + h]: target-time calendar (known in advance),
    target lags at t and earlier (lag >= h from the target), temp_c / ghi_wm2 and the 24-h mean temperature at t
    (at t + h with `perfect_weather`, the labelled sensitivity), and per-series meta. Rows with any NaN feature or
    target are dropped. Returns X, y_target, series_key_idx, t_idx, rows dropped."""
    h, spd = horizon_steps, steps_per_day
    week = 7 * spd
    n = len(index)
    cal = np.vstack([calendar(index)[h:], np.full((h, 4), np.nan)])   # row t: calendar at t + h
    w_at = -h if perfect_weather else 0                                  # shift: weather at t + h, else at t
    temp, ghi = (weather[c].to_numpy(dtype=float) for c in ("temp_c", "ghi_wm2"))
    wx = np.column_stack([_shift(temp, w_at), _shift(ghi, w_at), _shift(_rolling_mean(temp, spd), w_at)])
    blocks, targets, keys, times, dropped = [], [], [], [], 0
    for k, (name, y) in enumerate(series.items()):
        y = np.asarray(y, dtype=float)
        lags = [_shift(y, lag) for lag in (0, 1, 2, 3, 4, 8, spd - 4, spd, week - 4, week)]
        m = np.tile([float(meta[name][key]) for key in sorted(meta[name])], (n, 1))
        x = np.column_stack([cal, *lags, _rolling_mean(y, spd // 24), _rolling_mean(y, spd), wx, m])
        yt = _shift(y, -h)
        ok = ~np.isnan(x).any(axis=1) & ~np.isnan(yt)
        dropped += int((~ok[:n - h]).sum())
        blocks.append(x[ok])
        targets.append(yt[ok])
        times.append(np.flatnonzero(ok))
        keys.append(np.full(ok.sum(), k))
    return np.vstack(blocks), np.concatenate(targets), np.concatenate(keys), np.concatenate(times), dropped
