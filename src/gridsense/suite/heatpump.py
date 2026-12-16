"""Finding 2 (spec docs/specs/2026-12-14-district-wpuq-forecasting.md): home_total vs home_household, paired over homes.

Reads only the per-home scores the runner keeps on each bound row (`per_series`: series, part, n_steps, pinball,
persistence_pinball, skill, margin, train_mean, relative_margin). Skill = 1 - pinball(model) / pinball(persistence) on
the same steps and level; the margin (unused headroom) is compared at the matched level only, in kW and relative to
the home's train-period mean of the same target (the headline: a larger load alone does not count as harder). n is the number of homes that have a value for both
targets in that part; a home without one is left out, never filled. The runner scores both targets of a home on the
same forecast times (the intersection of their steps), so `n_steps` is the steps of the compared homes, summed.
n_effective is the number of homes with a non-zero difference: the pairs the Wilcoxon test uses (scipy drops zeros).
"""
from __future__ import annotations

import numpy as np
from scipy.stats import wilcoxon

MODELS = ("gbm_quantile", "gbm_conformal", "pwcf")
LEVELS = (0.98, "matched")
PARTS = ("all", "winter", "rest")
MARGINS = ("relative_margin", "margin")   # relative first: the headline row
NA_ZERO = "n/a (no home with a non-zero difference)"


def compare(rows: list[dict]) -> list[dict]:
    """One entry per (window, horizon, model, level, metric, part) with both home targets present."""
    by_key: dict[tuple, dict] = {}
    for r in rows:
        if r["target"] in ("home_total", "home_household") and r["model"] in MODELS and r["level"] in LEVELS \
                and "per_series" in r:
            by_key.setdefault((r["window"], r["horizon_min"], r["model"], r["level"]), {})[r["target"]] = r
    out = []
    for (window, horizon, model, level), pair in by_key.items():
        if len(pair) != 2:
            continue
        for metric in ("skill",) + (MARGINS if level == "matched" else ()):
            for part in PARTS:
                total, household = (_values(pair[t], part, metric) for t in ("home_total", "home_household"))
                homes = sorted(set(total) & set(household), key=lambda h: (len(h), h))
                steps = _steps(pair["home_total"], part)
                out.append({"window": window, "horizon_min": horizon, "model": model, "level": level,
                            "metric": metric, "part": part, "homes": homes,
                            "n_steps": sum(steps[h] for h in homes),
                            **paired([total[h] for h in homes], [household[h] for h in homes])})
    return out


def _values(row: dict, part: str, metric: str) -> dict:
    return {e["series"]: e[metric] for e in row["per_series"]
            if e["part"] == part and e[metric] is not None and np.isfinite(e[metric])}


def _steps(row: dict, part: str) -> dict:
    return {e["series"]: e["n_steps"] for e in row["per_series"] if e["part"] == part}


def paired(total: list[float], household: list[float]) -> dict:
    """Median of each side, median and quartiles of total - household, two-sided Wilcoxon signed-rank p."""
    n = len(total)
    if not n:
        return {"n_homes": 0, "n_effective": 0, "median_total": None, "median_household": None, "median_difference": None,
                "difference_q25": None, "difference_q75": None, "p_value": "n/a (0 homes)"}
    d = np.asarray(total, dtype=float) - np.asarray(household, dtype=float)
    p = float(wilcoxon(d).pvalue) if np.any(d != 0) else NA_ZERO
    return {"n_homes": n, "n_effective": int(np.count_nonzero(d)), "median_total": float(np.median(total)), "median_household": float(np.median(household)),
            "median_difference": float(np.median(d)), "difference_q25": float(np.percentile(d, 25)),
            "difference_q75": float(np.percentile(d, 75)), "p_value": p}
