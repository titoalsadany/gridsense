"""Deployment diagnostics for interval-start labels. Times are minutes."""
import numpy as np


def train_cohort(wide, train):
    from .wpuq_source import select_homes, TRANSFORMER
    history = wide.iloc[train]
    if history.empty or not history[TRANSFORMER].notna().any():
        raise ValueError("No transformer history for selection")
    return select_homes(history, sorted(set(history.index.year)))


def alarms(truth, forecast, limit, h, step=15):
    """Match runs one to one by first overlap. A continuous alarm earns at most one hit."""
    y, f = np.asarray(truth), np.asarray(forecast)
    ok = np.isfinite(y) & np.isfinite(f)
    actual, warn = ok & (y > limit), ok & (f > limit)
    def runs(a):
        return np.flatnonzero(np.diff(np.r_[False, a, False])).reshape(-1, 2)
    alerts = runs(warn)
    j = unknown = missed = hits = 0
    leads = []
    for a, b in runs(actual):
        unseen = a == 0 or not ok[a-1]
        unknown += int(unseen)
        while j < len(alerts) and alerts[j, 1] <= a:
            j += 1
        if j < len(alerts) and alerts[j, 0] < b:
            hits += 1
            if not unseen:
                leads.append(int((h - 1 - max(0, alerts[j, 0]-a))*step))
            j += 1
        elif not unseen:
            missed += 1
    return dict(limit_kw=float(limit), scored=int(ok.sum()), alerts=len(alerts),
                minutes_warned=int(warn.sum())*step, minutes_outside=int((warn & ~actual).sum())*step,
                unmatched_alerts=len(alerts)-hits, unknown=unknown, missed=missed,
                timing={str(delay): dict(early=sum(x > delay for x in leads),
                         late=sum(x <= delay for x in leads),
                         median_advance_min=float(np.median(leads))-delay if leads else None)
                        for delay in (0, 5, 15)})
