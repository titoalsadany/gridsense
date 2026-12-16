import numpy as np

from gridsense.suite.models import (apply_offset, conformal_offset, fit_gbm, offset_for_success, persistence,
                                    pooled_design, seasonal_week)

SPD = 24  # hourly synthetic series; a week is 168 steps


def _series(rng, n=400):
    return {"feeder_0": rng.normal(10.0, 2.0, n), "transformer": rng.normal(50.0, 5.0, n)}


META = {"feeder_0": {"feeder_id": 0, "n_loads": 12, "rated_kw": 40.0, "scenario_code": 1},
        "transformer": {"feeder_id": -1, "n_loads": 30, "rated_kw": 110.0, "scenario_code": 1}}


def test_pooled_design_uses_no_future_values():
    rng = np.random.default_rng(0)
    series = _series(rng)
    t0 = 300
    X, _, key, t = pooled_design(series, META, horizon_steps=4, steps_per_day=SPD)
    changed = {k: v.copy() for k, v in series.items()}
    for v in changed.values():
        v[t0 + 1:] = rng.normal(1000.0, 300.0, len(v) - t0 - 1)
    X2, _, key2, t2 = pooled_design(changed, META, horizon_steps=4, steps_per_day=SPD)
    past = t <= t0
    assert past.sum() > 0 and (t == t0).sum() == 2  # row t0 exists for both series
    assert np.array_equal(key[past], key2[t2 <= t0]) and np.array_equal(t[past], t2[t2 <= t0])
    assert np.array_equal(X[past], X2[t2 <= t0])


def test_pooled_design_target_meta_and_rows():
    rng = np.random.default_rng(1)
    series = _series(rng)
    X, y, key, t = pooled_design(series, META, horizon_steps=4, steps_per_day=SPD)
    names = list(series)
    for k in (0, 1):
        rows = key == k
        assert np.array_equal(y[rows], series[names[k]][t[rows] + 4])
        assert t[rows].min() == 7 * SPD and t[rows].max() == 400 - 1 - 4  # first full week lag, last target
        assert np.array_equal(X[rows][:, -4:], np.tile([[META[names[k]][m] for m in
                                                          ("feeder_id", "n_loads", "rated_kw", "scenario_code")]],
                                                         (rows.sum(), 1)))
    assert not np.isnan(X).any()


def test_persistence_and_seasonal_week():
    y = np.arange(300, dtype=float)
    p = persistence(y, 3)
    assert p[10] == 10.0 and np.isnan(p[-3:]).all() and not np.isnan(p[:-3]).any()
    s = seasonal_week(y, 3, SPD)
    assert s[200] == 200 + 3 - 168  # value one week before the target time
    assert np.isnan(s[:165]).all() and s[165] == 0.0 and np.isnan(s[-3:]).all()


def test_fit_gbm_quantile_runs():
    rng = np.random.default_rng(2)
    X = rng.normal(size=(500, 3))
    y = X[:, 0] + rng.normal(size=500)
    m = fit_gbm(X, y, loss="quantile", quantile=0.9, seed=0)
    assert m.max_iter == 300 and m.learning_rate == 0.05 and m.quantile == 0.9
    assert np.mean(y <= m.predict(X)) > 0.8


def test_conformal_offset_finite_sample():
    assert conformal_offset(np.arange(1, 100, dtype=float), 0.9) == 90.0
    assert conformal_offset(np.arange(1, 10, dtype=float), 0.98) == np.inf  # ceil(10 * 0.98) = 10 > 9


def test_conformal_coverage_iid():
    rng = np.random.default_rng(0)
    cal, test = rng.normal(size=2000), rng.normal(size=20000)
    off = conformal_offset(cal, 0.98)
    assert np.mean(test <= off) >= 0.975


def test_offset_for_success_matches_target():
    rng = np.random.default_rng(3)
    point = np.round(rng.normal(20.0, 3.0, 1000) * 64) / 64  # dyadic grid: bound arithmetic is exact
    truth = np.round((point + rng.normal(0.0, 1.0, 1000)) * 64) / 64
    for direction, res in (("upper", truth - point), ("lower", point - truth)):
        for target in (0.5, 0.9, 0.95, 0.973):
            off = offset_for_success(res, target)
            bound = apply_offset(point, off, direction)
            ok = truth <= bound if direction == "upper" else truth >= bound
            assert ok.mean() >= target
            smaller = np.max(res[res < off])
            bound = apply_offset(point, smaller, direction)
            ok = truth <= bound if direction == "upper" else truth >= bound
            assert ok.mean() < target


def test_apply_offset_lower_subtracts():
    p = np.array([1.0, 2.0, 3.0])
    assert np.array_equal(apply_offset(p, 0.5, "lower"), [0.5, 1.5, 2.5])
    assert np.array_equal(apply_offset(p, 0.5, "upper"), [1.5, 2.5, 3.5])
