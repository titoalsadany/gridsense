import numpy as np
import pandas as pd
import pytest
from gridsense import hybrid as p


def test_future_mutation():
    i = pd.date_range("2020-01-01", periods=3400, freq="15min")
    y = np.random.default_rng(42).normal(size=len(i))
    x, b = p.features(y, i)
    y[3001:] += 900
    u, v = p.features(y, i)
    np.testing.assert_equal(x[:3001], u[:3001])
    np.testing.assert_equal(b[:3001], v[:3001])
    assert np.isfinite(b[3000])
    with pytest.raises(ValueError):
        p.features(y[1:], i.delete(200))


def test_no_labels_cross_boundaries():
    i = pd.date_range("2020-01-01", periods=1200, freq="15min")
    tr, va, te = p.partition(i, np.arange(len(i)) < 1196, i[300], i[600])
    assert tr[-1] + 4 < va[0] and va[-1] + 4 < te[0]
    assert te[-1] + 4 == 1199


def test_cumulative_energy_masks_interpolation_and_resets():
    c = "DE_KN_residential1_grid_import"
    s = p.opsd(
        pd.DataFrame(
            {c: [1, 1.25, 2, 3, 1, 1.5], "interpolated": ["", "", c, "", "", ""]}
        )
    )[c]
    np.testing.assert_equal(s.values, [np.nan, 1, np.nan, np.nan, np.nan, 2])


def test_upper_loss_asymmetry():
    assert p.loss(2.0, 1.0) == pytest.approx(49 * p.loss(2.0, 3.0))


def test_detector_prefix():
    from gridsense.hybrid_anomaly import detector, Autoencoder

    x = np.arange(96, dtype=float)[None, :] / 96
    net = Autoencoder().eval()

    def f():
        return detector(net, x, np.zeros_like(x), np.ones_like(x), np.zeros((1, 7)))

    a = f()
    x[:, 36:] = 4
    b = f()
    for k in a:
        np.testing.assert_equal(a[k][:, :36], b[k][:, :36])
