"""Anomaly detection on simulated smart-meter net power, with labelled injected faults.

Anomaly types follow the low-voltage cases studied at ie3 (Balouchi Anaraki et al., ISGT Europe 2024:
unexpected changes in usage, unregistered PV, sudden load changes) plus two data faults.
Detectors work on one meter-day at a time and are trained on clean data from the training period.
"""
from __future__ import annotations

import numpy as np
from sklearn.ensemble import IsolationForest

DAY = 96
TYPES = ("unregistered_pv", "load_step", "stuck_meter", "unregistered_ev", "outage")


def inject(meters_kw: np.ndarray, pv_shape: np.ndarray, days: np.ndarray, rate: float, seed: int):
    """Return (corrupted copy, labels) with labels[meter, day] = type index + 1, or 0 for normal."""
    rng = np.random.default_rng(seed)
    data = meters_kw.copy()
    n_m, t = data.shape
    labels = np.zeros((n_m, t // DAY), int)
    for m in range(n_m):
        for d in days:
            if rng.random() >= rate:
                continue
            kind = rng.integers(len(TYPES))
            s = slice(d * DAY, (d + 1) * DAY)
            if kind == 0:
                data[m, s] -= rng.uniform(3, 8) * pv_shape[s]
            elif kind == 1:
                start = d * DAY + rng.integers(0, DAY // 2)
                data[m, start:(d + 1) * DAY] += rng.uniform(1.5, 4)
            elif kind == 2:
                data[m, s] = data[m, d * DAY]
            elif kind == 3:
                start = d * DAY + rng.integers(17 * 4, 21 * 4)
                data[m, start:min(start + rng.integers(8, 20), (d + 1) * DAY)] += 11.0  # stays inside its labelled day
            else:
                start = d * DAY + rng.integers(0, DAY // 2)
                data[m, start:start + rng.integers(8, 40)] = 0.0
            labels[m, d] = kind + 1
    return data, labels


def day_features(data: np.ndarray) -> np.ndarray:
    """(n_meter, n_day, n_feat): level, spread, extremes, night/midday/evening means, flatness, zeros, jumps."""
    n_m, t = data.shape
    x = data[:, : (t // DAY) * DAY].reshape(n_m, t // DAY, DAY)
    diff = np.abs(np.diff(x, axis=2))
    feats = [x.mean(2), x.std(2), x.min(2), x.max(2),
             x[:, :, 0:20].mean(2), x[:, :, 44:60].mean(2), x[:, :, 68:88].mean(2),
             (diff < 1e-9).mean(2), (np.abs(x) < 1e-9).mean(2), diff.max(2)]
    return np.stack(feats, axis=2)


def rolling_z(features: np.ndarray, window: int = 28) -> np.ndarray:
    """Robust z-score of each meter-day against the same meter's previous `window` days.

    Uses only the past, so it is available at detection time, and it follows the season.
    MAD is floored at 10 % of the feature's spread across meters, so flat features stay finite.
    """
    n_m, n_d, n_f = features.shape
    z = np.full(features.shape, np.nan)
    floor = 0.1 * features.reshape(-1, n_f).std(0) + 1e-6
    for d in range(window, n_d):
        past = features[:, d - window:d]
        med = np.median(past, axis=1)
        mad = np.maximum(np.median(np.abs(past - med[:, None]), axis=1) * 1.4826, floor)
        z[:, d] = (features[:, d] - med) / mad
    return z


def fit_detect(features, labels, train_days, test_days, contamination, seed) -> dict:
    """Isolation Forest on rolling robust z-scores, trained on clean days just before the test period."""
    z = rolling_z(features)
    train = z[:, train_days].reshape(-1, z.shape[2])
    forest = IsolationForest(n_estimators=300, contamination=contamination, random_state=seed).fit(train)
    test = z[:, test_days].reshape(-1, z.shape[2])
    flag = forest.predict(test) == -1
    lab = labels[:, test_days].reshape(-1)
    # Transparent baseline: any feature beyond 6 robust standard deviations of the meter's last 28 days.
    base_flag = (np.abs(test) > 6).any(axis=1)
    return {"isolation_forest": _scores(flag, lab), "rolling_zscore_baseline": _scores(base_flag, lab)}


def _scores(flag, lab):
    anomal = lab > 0
    tp = int((flag & anomal).sum())
    fp = int((flag & ~anomal).sum())
    fn = int((~flag & anomal).sum())
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    per_type = {name: float(flag[lab == i + 1].mean()) if (lab == i + 1).any() else None for i, name in enumerate(TYPES)}
    return {"precision": p, "recall": r, "f1": 2 * p * r / (p + r) if p + r else 0.0,
            "false_alarm_rate": float(flag[~anomal].mean()), "recall_by_type": per_type,
            "meter_days": int(len(lab)), "anomalous_meter_days": int(anomal.sum())}
