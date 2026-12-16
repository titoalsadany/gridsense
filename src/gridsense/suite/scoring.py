"""Scoring of upper/lower bounds against the truth, and the "beats PWCF or not" verdict.

All functions take aligned arrays (element i of `bound` is the bound for the truth at element i). A bound with
direction "upper" is covered when truth <= bound; a "lower" bound is covered when truth >= bound.
"""
from __future__ import annotations

import numpy as np

from gridsense.forecast import _runs, warning_split

NA_EVENTS = "n/a (0 events)"
PWCF = "pwcf"


def _signed_excess(truth, bound, direction: str) -> np.ndarray:
    """Positive where the bound is violated, negative where it holds with room to spare."""
    truth, bound = np.asarray(truth, dtype=float), np.asarray(bound, dtype=float)
    if direction == "upper":
        return truth - bound
    if direction == "lower":
        return bound - truth
    raise ValueError(f"direction must be 'upper' or 'lower', got {direction!r}")


def success_rate(truth, bound, direction: str) -> float:
    return float(np.mean(_signed_excess(truth, bound, direction) <= 0))


def mean_margin(truth, bound, direction: str) -> float:
    """Mean unused headroom: bound - truth (upper) or truth - bound (lower), counting violated steps as 0.

    The brief's hand example (margin 0.4, where the plain mean of bound - truth is 0.1) fixes this clipping.
    """
    return float(np.mean(np.maximum(-_signed_excess(truth, bound, direction), 0.0)))


def pinball(truth, bound, level: float, direction: str) -> float:
    """Quantile loss of `bound` as the `level` quantile (upper) or the `1 - level` quantile (lower)."""
    tau = level if direction == "upper" else 1.0 - level
    diff = np.asarray(truth, dtype=float) - np.asarray(bound, dtype=float)
    return float(np.mean(np.maximum(tau * diff, (tau - 1.0) * diff)))


def crps_from_quantiles(truth, quantiles: dict[float, np.ndarray]) -> float:
    """Approximate CRPS as 2 x the mean pinball loss over the given quantile levels."""
    return float(2.0 * np.mean([pinball(truth, q, level, "upper") for level, q in quantiles.items()]))


def events(truth, bound, limit: float, direction: str, horizon_steps: int, step_min: int) -> dict:
    """Step-level recall and precision plus event counts as v0.1 `forecast.event_scores`, and the early-warning split.

    "upper": actual = truth > limit, warning = bound > limit; "lower": below the limit. recall = tp/(tp+fn) and
    precision = tp/(tp+fp) over steps. `events` counts runs of actual steps, `events_warned` the runs holding at
    least one warning step. The arrays are aligned to the target time (the bound at s was issued at
    s - horizon_steps); `forecast.warning_split` adds early / late / missed, the median lead in minutes (steps of
    `step_min`) and false alarms, the rate per 30 days taken over the steps where truth and bound are not NaN.
    """
    if direction not in ("upper", "lower"):
        raise ValueError(f"direction must be 'upper' or 'lower', got {direction!r}")
    truth, bound = np.asarray(truth, dtype=float), np.asarray(bound, dtype=float)
    ok = ~np.isnan(truth) & ~np.isnan(bound)
    actual, warn = (truth > limit, bound > limit) if direction == "upper" else (truth < limit, bound < limit)
    tp = int((actual & warn).sum())
    fp = int((~actual & warn).sum())
    fn = int((actual & ~warn).sum())
    runs = _runs(actual)
    return {"events": len(runs), "events_warned": sum(1 for a, b in runs if warn[a:b].any()),
            "recall": tp / (tp + fn) if tp + fn else NA_EVENTS,
            "precision": tp / (tp + fp) if tp + fp else "n/a (0 warnings)",
            **warning_split(actual, warn, horizon_steps, step_min, int(ok.sum()), ok)}


def peak_events(truth, forecast, limit: float, horizon_steps: int, step_min: int) -> dict:
    """`events` for the upper direction at `limit` (kW), plus the limit and false alarms per week.

    One false-alarm definition, the initial one in `forecast.warning_split`: a run of steps with the forecast above
    the limit that touches no step whose truth is above it. Per week = that count per 7 days of scored steps (steps
    where truth and forecast are both present).
    """
    ev = events(truth, forecast, limit, "upper", horizon_steps, step_min)
    n = int((~np.isnan(np.asarray(truth, dtype=float)) & ~np.isnan(np.asarray(forecast, dtype=float))).sum())
    per_week = ev["false_alarms"] * 7 * 1440 / (n * step_min) if n else "n/a (0 steps)"
    return {"limit_kw": float(limit), **ev, "false_alarms_per_week": per_week}


def verdict(rows: list[dict]) -> dict[str, dict]:
    """Per (target, horizon, interval, window): does any matched-level model beat the PWCF reference?

    A model beats PWCF only if its success rate is at least PWCF's AND its margin is strictly smaller:
    a wider bound that is merely safer does not win.
    """
    groups: dict[str, list[dict]] = {}
    for r in rows:
        groups.setdefault(f"{r['target']}|{r['horizon_min']}|{r['interval_min']}|{r['window']}", []).append(r)
    out = {}
    for key, rs in groups.items():
        refs = [r for r in rs if r["model"] == PWCF]
        if len(refs) > 1:
            raise ValueError(f"{len(refs)} {PWCF} rows for {key}; expected one")
        if not refs:
            out[key] = {"reference_success": None, "reference_margin": None, "winners": [],
                        "statement": "no PWCF reference"}
            continue
        ref = refs[0]
        winners = sorted({r["model"] for r in rs if r["model"] != PWCF and r["level"] == "matched"
                          and r["success"] >= ref["success"] and r["margin"] < ref["margin"]})
        if winners:
            statement = f"{', '.join(winners)} {'beats' if len(winners) == 1 else 'beat'} {PWCF}"
        else:
            statement = f"no model beats {PWCF}"
        out[key] = {"reference_success": ref["success"], "reference_margin": ref["margin"], "winners": winners,
                    "statement": statement}
    return out
