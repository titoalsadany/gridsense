"""Short-term forecasting of transformer loading, with honest baselines.

Rules: chronological split only; features use values known at forecast time (t and earlier);
the model is fitted on the training period only. A quantile model gives a pseudo-worst-case
forecast (upper bound) in the spirit of Balouchi et al., evaluated by its coverage.
"""
from __future__ import annotations

import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor

DAY, WEEK = 96, 672


def features(y: np.ndarray, extra: dict[str, np.ndarray] | None = None) -> np.ndarray:
    t = np.arange(len(y))
    tod = (t % DAY) / DAY
    dow = (t // DAY) % 7
    cols = [np.sin(2 * np.pi * tod), np.cos(2 * np.pi * tod), dow, (dow >= 5).astype(float)]
    for lag in (0, 1, 2, 3, 4, 8, DAY - 4, DAY, WEEK - 4, WEEK):
        cols.append(_shift(y, lag))
    cols.append(_rolling_mean(y, 4))
    cols.append(_rolling_mean(y, DAY))
    for series in (extra or {}).values():
        cols.append(_shift(series, 0))
    return np.column_stack(cols)


def _shift(x, lag):
    out = np.full(len(x), np.nan)
    out[lag:] = x[:len(x) - lag] if lag else x
    return out


def _rolling_mean(x, n):
    c = np.concatenate([[0.0], np.cumsum(x)])
    out = np.full(len(x), np.nan)
    out[n - 1:] = (c[n:] - c[:-n]) / n
    return out


def target(y, horizon):
    out = np.full(len(y), np.nan)
    out[:-horizon] = y[horizon:]
    return out


def evaluate(y: np.ndarray, horizon: int, split: tuple[int, int], seed: int = 0) -> dict:
    """Train on [WEEK, split[0]), validate on [split[0], split[1]), test on [split[1], end)."""
    x = features(y)
    yt = target(y, horizon)
    ok = ~np.isnan(x).any(axis=1) & ~np.isnan(yt)
    idx = np.arange(len(y))
    tr = ok & (idx < split[0])
    te = ok & (idx >= split[1])
    model = HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, random_state=seed).fit(x[tr], yt[tr])
    upper = HistGradientBoostingRegressor(loss="quantile", quantile=0.95, max_iter=300, learning_rate=0.05,
                                          random_state=seed).fit(x[tr], yt[tr])
    preds = {
        "persistence": y[idx[te]],
        "seasonal_week": y[idx[te] + horizon - WEEK],
        "gradient_boosting": model.predict(x[te]),
    }
    truth = yt[te]
    metrics = {name: {"mae": float(np.mean(np.abs(p - truth))), "rmse": float(np.sqrt(np.mean((p - truth) ** 2)))}
               for name, p in preds.items()}
    q = upper.predict(x[te])
    metrics["pseudo_worst_case_q95"] = {"coverage": float(np.mean(truth <= q)),
                                        "mean_margin": float(np.mean(q - truth))}
    return {"horizon_steps": horizon, "test_index": idx[te], "truth": truth, "preds": preds, "upper": q,
            "metrics": metrics, "model": model, "upper_model": upper}


def event_scores(truth, predicted, threshold, horizon) -> dict:
    """Did a forecast made `horizon` steps earlier warn about each step above the threshold?"""
    actual = truth > threshold
    warn = predicted > threshold
    tp = int((actual & warn).sum())
    fp = int((~actual & warn).sum())
    fn = int((actual & ~warn).sum())
    events = _runs(actual)
    caught = sum(1 for a, b in events if warn[a:b].any())
    lead = []
    for a, b in events:
        hits = np.flatnonzero(warn[a:b])
        if len(hits):
            lead.append((horizon - hits[0]) * 15)
    return {"threshold": threshold, "steps_above": int(actual.sum()), "precision": tp / (tp + fp) if tp + fp else None,
            "recall": tp / (tp + fn) if tp + fn else None, "events": len(events), "events_warned": caught,
            "median_lead_minutes": float(np.median(lead)) if lead else None,
            **warning_split(actual, warn, horizon, 15)}


def warning_split(actual, warn, horizon_steps: int, step_min: int, n_scored: int | None = None,
                  scored=None) -> dict:
    """Early / late / missed events and false-alarm runs (docs/specs/2026-12-11-warning-lead-time.md).

    `actual` and `warn` are boolean and aligned to the target time s; the flag at s was issued at s - horizon_steps.
    An event [a, b) is early when its earliest flagged step s* was issued before onset (i* = s* - h < a), late when
    flagged but i* >= a, missed when no step in [a, b) is flagged. A false alarm is a run of flagged steps touching
    no event step. Steps that are neither actual nor flagged (NaN separators) break runs. `n_scored` (default: all
    steps) is the number of scored steps the false-alarm rate per 30 days is taken over. An event that starts the
    series, or follows a step that is not `scored` (default: every step scored), has an unseen onset: it is counted
    in `events_onset_unknown` and not as early, late or missed, since its lead time cannot be known.
    """
    actual, warn = np.asarray(actual, dtype=bool), np.asarray(warn, dtype=bool)
    scored = np.ones(len(actual), bool) if scored is None else np.asarray(scored, dtype=bool)
    early = late = missed = unknown = 0
    leads = []
    for a, b in _runs(actual):
        if a == 0 or not scored[a - 1]:
            unknown += 1
            continue
        hits = np.flatnonzero(warn[a:b])
        if not len(hits):
            missed += 1
            continue
        i_star = a + int(hits[0]) - horizon_steps
        if i_star < a:
            early += 1
            leads.append((a - i_star) * step_min)
        else:
            late += 1
    false_alarms = sum(1 for a, b in _runs(warn) if not actual[a:b].any())
    n = len(actual) if n_scored is None else n_scored
    return {"events_early": early, "events_late": late, "events_missed": missed, "events_onset_unknown": unknown,
            "median_lead_min": float(np.median(leads)) if leads else "n/a (0 early)",
            "false_alarms": false_alarms,
            "false_alarms_per_30d": false_alarms * 30 * 1440 / (n * step_min) if n else "n/a (0 steps)"}


def _runs(mask):
    edges = np.diff(np.concatenate([[0], mask.astype(int), [0]]))
    return list(zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)))
