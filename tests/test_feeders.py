import numpy as np
import pandas as pd
from gridsense.feeders import prepare, H


def test_preinstallation_readings_cannot_affect_hybrid():
    start = pd.Timestamp("2025-01-01", tz="UTC")
    i = pd.date_range(start - pd.Timedelta(days=60), periods=74 * 96, freq="15min")
    s = pd.Series(np.arange(len(i), dtype=float), index=i)
    a = prepare(s, start, 45)
    s.iloc[: 15 * 96] = -100000
    b = prepare(s, start, 45)
    for left, right in zip(a[1:], b[1:]):
        np.testing.assert_equal(left, right)
    assert a[4].min() >= 28 * 96 - 1


def test_seven_days_includes_calibration_and_gap():
    start = pd.Timestamp("2025-01-01", tz="UTC")
    i = pd.date_range(start - pd.Timedelta(days=7), periods=21 * 96, freq="15min")
    s = pd.Series(np.ones(len(i)), index=i)
    idx, x, _, _, tr, va, te = prepare(s, start, 7)
    assert idx[0] == i[0] and np.isnan(x[tr, 4]).all()
    assert tr.max() + H < va.min() and va.max() + H < te.min()
    assert idx[te.min()] == start and len(va) == 92
