"""WPuQ audit: the pure functions behind `scripts/wpuq_audit.py` and docs/data_card_wpuq.md (spec
docs/specs/2026-12-14-meters-wpuq-loader.md, items 3-6).

Every function works on a regular 15-min grid (missing steps are NaN rows, as the loader stores them).
Conventions: a gap is a maximal run of NaN steps; a flat run is a maximal run of identical non-NaN consecutive
values, and its duration is steps x 15 min (16 identical values = 4 h). Ids follow the loader: `SFHnn` (home),
`SFHnn_HP` (heat pump), `PV_*` (PV inverter, generation positive in WPuQ), `TRANSFORMER`.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

STEP_H = 0.25
FLAT_MIN_H = 4.0
TRANSFORMER = "TRANSFORMER"
MIN_COVERAGE = 0.8          # a meter below this non-NaN share of the transformer's metered steps is left out of the consistency check
MIDDAY_HOURS_UTC = (10, 13)  # [first, end) UTC hours for the with-PV vs PV-added-back difference


def runs(flags: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Start index and length of every maximal run of True values."""
    f = np.asarray(flags, dtype=bool).astype(np.int8)
    edges = np.diff(np.concatenate(([0], f, [0])))
    starts = np.flatnonzero(edges == 1)
    return starts, np.flatnonzero(edges == -1) - starts


def flat_runs(p: np.ndarray, min_hours: float = FLAT_MIN_H) -> tuple[np.ndarray, np.ndarray]:
    """Length (steps) and value of each flat run lasting at least `min_hours`. NaN never equals NaN, so a NaN
    step ends a run."""
    p = np.asarray(p, dtype=float)
    starts, links = runs(p[1:] == p[:-1])        # a run of L equal values has L - 1 equal neighbours
    lengths = links + 1
    keep = lengths * STEP_H >= min_hours
    return lengths[keep], p[starts[keep]]


def quantile(v: np.ndarray, q: float) -> float | None:
    return float(np.percentile(v, q)) if v.size else None


def meter_stats(p: np.ndarray) -> dict:
    """Coverage, gaps, flat runs (>= 4 h), share of negative values and p50/p99/max of one meter's p_kw."""
    p = np.asarray(p, dtype=float)
    ok = ~np.isnan(p)
    _, gap_len = runs(~ok)
    flat_len, flat_val = flat_runs(p)
    v = p[ok]
    return {
        "steps": int(p.size),
        "coverage": float(ok.mean()) if p.size else 0.0,
        "gaps": int(gap_len.size),
        "longest_gap_h": float(gap_len.max() * STEP_H) if gap_len.size else 0.0,
        "flat_runs": int(flat_len.size),
        "flat_hours": float(flat_len.sum() * STEP_H),
        "flat_zero_hours": float(flat_len[flat_val == 0].sum() * STEP_H),
        "negative_share": float((v < 0).mean()) if v.size else None,
        "p50": quantile(v, 50), "p99": quantile(v, 99), "max": float(v.max()) if v.size else None,
    }


def home_ids_by_year(meters: pd.DataFrame) -> dict:
    """Per year: the home ids present (kind == home) and which appear / disappear against the previous year
    (None for the first year)."""
    homes = meters.loc[meters["kind"] == "home", ["time", "id"]]
    by_year = homes.groupby(homes["time"].dt.year)["id"].agg(lambda s: sorted(set(map(str, s))))
    out, prev = {}, None
    for year, ids in by_year.items():
        out[str(year)] = {"homes": ids, "count": len(ids),
                          "appear": None if prev is None else sorted(set(ids) - set(prev)),
                          "disappear": None if prev is None else sorted(set(prev) - set(ids))}
        prev = ids
    return out


def meter_groups(wide: pd.DataFrame) -> tuple[list[str], list[str]]:
    """(home and heat-pump columns, PV inverter columns) of a time x id table."""
    cols = [str(c) for c in wide.columns]
    return [c for c in cols if c.startswith("SFH")], [c for c in cols if c.startswith("PV_")]


def complete_steps(wide: pd.DataFrame) -> pd.Series:
    """True where the transformer and every metered column of `wide` (one year, time x id) are non-NaN."""
    return wide.notna().all(axis=1)


def covered(wide: pd.DataFrame, min_coverage: float = MIN_COVERAGE) -> tuple[pd.DataFrame, list[str]]:
    """(`wide` without the low-coverage meters, their ids). A meter is left out when its non-NaN share of the rows
    where the transformer is metered is below `min_coverage`; a home's household meter `SFHnn` and heat pump `SFHnn_HP` are left out together, so
    every home is either fully metered or counts with the unmetered homes. The transformer is always kept."""
    metered = wide[wide[TRANSFORMER].notna()]
    low = {c for c in wide.columns if c != TRANSFORMER and metered[c].notna().mean() < min_coverage}
    homes = {c.removesuffix("_HP") for c in low if c.startswith("SFH")}
    drop = sorted(c for c in wide.columns if c in low or (c.startswith("SFH") and c.removesuffix("_HP") in homes))
    return wide.drop(columns=drop), drop


def consistency(wide: pd.DataFrame, conventions: dict[str, int]) -> dict:
    """The consistency check of one year (time x id): low-coverage meters left out (`covered`), then the steps
    where the transformer and every remaining meter are non-NaN. Steps used, months covered (YYYY-MM), metered
    homes used, the metered-load p99, one `residual_summary` per convention (name -> pv_sign) and, when both
    `with_pv` and `pv_added_back` are given, the mean difference of their hourly profiles over MIDDAY_HOURS_UTC."""
    kept, excluded = covered(wide)
    loads, _ = meter_groups(kept)
    complete = complete_steps(kept)
    out = {"min_coverage": MIN_COVERAGE, "excluded": excluded, "meters_used": int(kept.shape[1]),
           "homes_used": sum(1 for c in loads if not c.endswith("_HP")), "steps": int(complete.sum()),
           "months": sorted(set(kept.index[complete].strftime("%Y-%m"))),
           "metered_load_p99": quantile(kept.loc[complete, loads].sum(axis=1).to_numpy(), 99)}
    out.update({name: residual_summary(residual(kept, s), kept[TRANSFORMER]) for name, s in conventions.items()})
    if "with_pv" in out and "pv_added_back" in out:
        a, b = out["pv_added_back"]["hourly_mean"], out["with_pv"]["hourly_mean"]
        diffs = [a[h] - b[h] for h in range(*MIDDAY_HOURS_UTC) if a[h] is not None and b[h] is not None]
        out["midday_hours_utc"] = list(MIDDAY_HOURS_UTC)
        out["midday_difference_kw"] = float(np.mean(diffs)) if diffs else None
    return out


def residual(wide: pd.DataFrame, pv_sign: int) -> pd.Series:
    """TRANSFORMER - sum(homes + heat pumps) + pv_sign * sum(PV inverters), at the complete steps only.

    PV generation is positive in WPuQ, so pv_sign = -1 makes PV generation reduce the residual, +1 adds the PV
    feed-in back (the PV supplies part of the load the transformer then does not carry), 0 ignores PV. The step
    set is the same for every sign: all columns of `wide` present."""
    loads, pv = meter_groups(wide)
    w = wide.loc[complete_steps(wide)]
    return w[TRANSFORMER] - w[loads].sum(axis=1) + pv_sign * w[pv].sum(axis=1)


def residual_summary(res: pd.Series, transformer: pd.Series) -> dict:
    """Steps, residual energy over transformer energy at the same steps, the 24 hourly means (UTC hour; None
    where an hour has no step) and p5/p50/p95/p99 (kW)."""
    if res.empty:
        return {"steps": 0, "energy_share": None, "hourly_mean": [None] * 24,
                "p5": None, "p50": None, "p95": None, "p99": None}
    hourly = res.groupby(res.index.hour).mean()
    v = res.to_numpy()
    return {"steps": int(res.size),
            "energy_share": float(res.sum() / transformer.loc[res.index].sum()),
            "hourly_mean": [float(hourly[h]) if h in hourly.index else None for h in range(24)],
            "p5": quantile(v, 5), "p50": quantile(v, 50), "p95": quantile(v, 95), "p99": quantile(v, 99)}


def run_above(s: pd.Series, at: int, threshold: float) -> tuple[int, int]:
    """First and last position (inclusive) of the run of consecutive values above `threshold` through
    position `at`."""
    above = (s.to_numpy() > threshold)
    if not above[at]:
        raise ValueError(f"position {at} is not above {threshold}")
    first, last = at, at
    while first > 0 and above[first - 1]:
        first -= 1
    while last < len(above) - 1 and above[last + 1]:
        last += 1
    return first, last


def peak_verdict(res_at_peak: float, res_p99: float, metered_at_peak: float, metered_p99: float) -> tuple[str, str]:
    """'suspect' when the unexplained part at the peak is above its p99 while the metered homes stay at or below
    their own p99 (the transformer jumps, the homes do not); otherwise 'plausible load'."""
    if res_at_peak > res_p99 and metered_at_peak <= metered_p99:
        return "suspect", (f"residual {res_at_peak:.1f} kW is above its p99 ({res_p99:.1f} kW) while the metered "
                           f"homes ({metered_at_peak:.1f} kW) stay at or below their p99 ({metered_p99:.1f} kW)")
    if metered_at_peak > metered_p99:
        return "plausible load", (f"the metered homes ({metered_at_peak:.1f} kW) are also above their p99 "
                                  f"({metered_p99:.1f} kW): the homes show the same peak (residual "
                                  f"{res_at_peak:.1f} kW, its p99 {res_p99:.1f} kW)")
    return "plausible load", (f"residual {res_at_peak:.1f} kW is within its p99 ({res_p99:.1f} kW): the metered "
                              f"load explains the peak as well as at any other step")


def split_coverage(transformer: pd.Series, parts: dict) -> dict:
    """Per split part (first, last step inclusive): grid steps and share of them with a transformer value."""
    out = {}
    for part, (first, last) in parts.items():
        steps = int((last - first) / pd.Timedelta(minutes=15)) + 1
        have = transformer.loc[first:last].notna().sum()
        out[part] = {"first": str(first), "last": str(last), "steps": steps,
                     "transformer_coverage": float(have / steps)}
    return out
